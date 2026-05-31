"""Agent 基类 — 统一 LLM 调用接口"""
import httpx
import time
import json
from typing import Optional
from config import settings, AgentConfig
from sqlalchemy.ext.asyncio import AsyncSession
from models import AgentLog


class BaseAgent:
    """所有 Agent 的基类，封装 OpenAI 兼容 API 调用"""

    name: str = "base"

    def __init__(self):
        self.config = settings.get_agent_config(self.name)

    async def call_llm(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int = 4096,
        temperature: Optional[float] = None,
    ) -> str:
        """调用 OpenAI 兼容 API"""
        temp = temperature if temperature is not None else self.config.temperature
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}",
        }
        payload = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temp,
        }

        start = time.time()
        async with httpx.AsyncClient(timeout=300.0) as client:
            resp = await client.post(
                f"{self.config.api_base}/chat/completions",
                headers=headers,
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()

        content = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})

        self._last_usage = {
            "input_tokens": usage.get("prompt_tokens", 0),
            "output_tokens": usage.get("completion_tokens", 0),
            "duration": time.time() - start,
            "model": self.config.model,
        }
        return content

    async def log_action(
        self,
        db: AsyncSession,
        novel_id: int,
        action: str,
        chapter_id: Optional[int] = None,
        status: str = "success",
        error_message: str = "",
    ):
        """记录 Agent 操作日志"""
        usage = getattr(self, "_last_usage", {})
        log = AgentLog(
            novel_id=novel_id,
            chapter_id=chapter_id,
            agent_name=self.name,
            action=action,
            input_tokens=usage.get("input_tokens", 0),
            output_tokens=usage.get("output_tokens", 0),
            duration_seconds=usage.get("duration", 0),
            model_used=usage.get("model", self.config.model),
            status=status,
            error_message=error_message,
        )
        db.add(log)
        await db.commit()

    def info(self) -> dict:
        return {
            "name": self.name,
            "api_base": self.config.api_base,
            "model": self.config.model,
            "temperature": self.config.temperature,
            "has_api_key": bool(self.config.api_key),
        }
