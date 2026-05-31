"""Character Designer Agent — 角色设计师"""
from agents.base import BaseAgent


class CharacterDesignerAgent(BaseAgent):
    name = "character"

    SYSTEM_PROMPT = """你是一位专业的角色设计师。你的职责是：
1. 根据大纲和世界观，设计立体、有深度的角色
2. 每个角色要有独特的性格、动机、缺陷
3. 角色关系要复杂且有张力
4. 主要角色要有清晰的成长弧线
5. 输出 JSON 格式，便于系统解析"""

    async def design_characters(
        self,
        title: str,
        genre: str,
        synopsis: str,
        outline: str,
        world_setting: str,
    ) -> str:
        prompt = f"""根据以下小说信息，设计主要角色：

标题：{title}
题材：{genre}
概要：{synopsis}
大纲：{outline[:2000]}
世界观：{world_setting[:1000]}

请输出 JSON 格式：
{{
  "characters": [
    {{
      "name": "角色名",
      "role": "protagonist/antagonist/supporting",
      "age": "年龄",
      "gender": "性别",
      "appearance": "外貌描写",
      "personality": "性格特点",
      "background": "背景故事",
      "motivation": "核心动机",
      "flaw": "性格缺陷",
      "arc": "成长弧线（从A到B的变化）",
      "relationships": [
        {{"target": "另一个角色名", "type": "关系类型", "description": "关系描述"}}
      ],
      "speaking_style": "说话风格/口头禅",
      "skills": "能力/技能"
    }}
  ]
}}

要求：
- 主角 1-2 个，配角 3-5 个，反派 1-2 个
- 角色之间要有复杂的关系网
- 每个角色都要有独特的辨识度
- 输出纯 JSON"""

        return await self.call_llm(prompt, self.SYSTEM_PROMPT, max_tokens=6000)
