"""Director Agent — 总导演，生成整体大纲和协调流程"""
from agents.base import BaseAgent


class DirectorAgent(BaseAgent):
    name = "director"

    SYSTEM_PROMPT = """你是一位资深小说策划总监。你的职责是：
1. 根据用户提供的题材、风格、概要，生成一份完整的小说大纲
2. 大纲要包含：起承转合的结构、每章的核心事件、高潮和转折点
3. 输出格式必须严格遵循 JSON

你擅长各类题材：玄幻、都市、科幻、言情、悬疑、历史等。"""

    async def generate_outline(
        self,
        title: str,
        genre: str,
        style: str,
        synopsis: str,
        world_setting: str,
        target_chapters: int,
        language: str = "中文",
    ) -> str:
        """生成完整小说大纲"""
        prompt = f"""请为以下小说生成一份详细大纲：

标题：{title}
题材：{genre}
风格：{style}
语言：{language}
概要：{synopsis}
世界观：{world_setting}
目标章节数：{target_chapters}

请输出 JSON 格式：
{{
  "title": "小说标题",
  "total_chapters": {target_chapters},
  "structure": {{
    "act1": {{"name": "第一幕名称", "chapters": [1, N], "summary": "概述"}},
    "act2": {{"name": "第二幕名称", "chapters": [N+1, M], "summary": "概述"}},
    "act3": {{"name": "第三幕名称", "chapters": [M+1, {target_chapters}], "summary": "概述"}}
  }},
  "chapters": [
    {{
      "number": 1,
      "title": "章节标题",
      "summary": "本章核心内容概述（100-200字）",
      "key_events": ["事件1", "事件2"],
      "characters_involved": ["角色1"],
      "emotional_arc": "情绪走向"
    }}
  ],
  "themes": ["主题1", "主题2"],
  "tone": "整体基调"
}}

注意：
- 每章摘要 100-200 字，要具体到情节细节
- 章节之间要有逻辑递进关系
- 高潮章节要有明确标注
- 输出纯 JSON，不要 markdown 代码块"""

        return await self.call_llm(prompt, self.SYSTEM_PROMPT, max_tokens=8192)
