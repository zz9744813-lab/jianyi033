"""Writer Agent — 核心写手，负责章节正文的撰写"""
from agents.base import BaseAgent
from config import settings


class WriterAgent(BaseAgent):
    name = "writer"

    SYSTEM_PROMPT = """你是一位才华横溢的小说写手。你的写作特点：
1. 文笔流畅，画面感强，善用五感描写
2. 对话自然生动，符合角色性格
3. 节奏把控精准，张弛有度
4. 善于营造氛围和情感共鸣
5. 严格遵循写作方案和角色设定

写作要求：
- 不要用"他/她心想"这种偷懒写法，用行为和细节展现内心
- 避免同义词重复（如连续用"说道"）
- 场景转换要自然
- 每章字数在指定范围内"""

    async def write_chapter(
        self,
        chapter_number: int,
        chapter_title: str,
        chapter_plan: str,
        characters: str,
        world_setting: str,
        previous_content: str,
        previous_summary: str,
        language: str = "中文",
    ) -> str:
        min_words = settings.chapter_min_words
        max_words = settings.chapter_max_words

        prompt = f"""请撰写第 {chapter_number} 章的完整正文。

## 章节标题
{chapter_title}

## 写作方案
{chapter_plan}

## 角色参考
{characters[:2000]}

## 世界观参考
{world_setting[:1000]}

## 前情提要
{previous_summary if previous_summary else "这是第一章。"}

## 上一章末尾（衔接用）
{previous_content[-2000:] if previous_content else "无。"}

---

要求：
- 语言：{language}
- 字数：{min_words}-{max_words} 字
- 直接输出正文内容，不要加"第X章"标题
- 不要有任何元叙述或写作说明
- 以故事内容开头，以悬念或情绪收尾"""

        return await self.call_llm(prompt, self.SYSTEM_PROMPT, max_tokens=12000)
