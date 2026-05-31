"""Summarizer Agent — 章节摘要生成器，维护上下文记忆"""
from agents.base import BaseAgent


class SummarizerAgent(BaseAgent):
    name = "summarizer"

    SYSTEM_PROMPT = """你是一位精准的文本摘要师。你的职责是：
1. 为每章生成结构化摘要，保留所有关键信息
2. 摘要要包含：主要事件、角色状态变化、伏笔、情感线
3. 摘要要为下一章的写作提供足够的上下文
4. 保持客观，不添加个人解读"""

    async def summarize_chapter(
        self,
        chapter_number: int,
        chapter_content: str,
        previous_summary: str = "",
    ) -> str:
        prompt = f"""请为第 {chapter_number} 章生成结构化摘要：

## 章节正文
{chapter_content[:6000]}

## 之前的摘要链
{previous_summary[:1000] if previous_summary else "无"}

请输出以下结构的摘要：

**第 {chapter_number} 章摘要**

📌 核心事件：
- 事件1
- 事件2

👥 角色状态：
- 角色A：当前位置/状态/情绪
- 角色B：...

🔗 关系变化：
- 角色A与角色B的关系发生了什么变化

🌱 伏笔/悬念：
- 新埋设的伏笔
- 已回收的伏笔

📊 主线推进：
- 主线故事推进到了什么阶段

⚡ 下章衔接：
- 本章结尾的状态，为下一章提供衔接信息

要求：200-400字，信息密度高，不遗漏关键细节。"""

        return await self.call_llm(prompt, self.SYSTEM_PROMPT, max_tokens=2000)
