"""Worldbuilder Agent — 世界观构建师"""
from agents.base import BaseAgent


class WorldbuilderAgent(BaseAgent):
    name = "worldbuilder"

    SYSTEM_PROMPT = """你是一位专业的世界观构建师。你的职责是：
1. 根据小说大纲和题材，构建完整、自洽的世界观
2. 包括：地理、历史、社会制度、魔法/科技体系、文化习俗等
3. 世界观要有内在逻辑，不能自相矛盾
4. 为后续写作提供丰富的细节参考"""

    async def build_world(
        self,
        title: str,
        genre: str,
        style: str,
        synopsis: str,
        outline: str,
    ) -> str:
        prompt = f"""根据以下小说信息，构建完整的世界观设定：

标题：{title}
题材：{genre}
风格：{style}
概要：{synopsis}
大纲摘要：{outline[:2000]}

请输出详细的世界观设定，包含以下维度：

## 1. 世界概况
- 世界名称、地理环境、主要地区

## 2. 历史背景
- 重要历史事件、时代背景

## 3. 社会结构
- 政治制度、社会阶层、主要势力

## 4. 力量体系
- 魔法/武功/科技体系的规则和限制

## 5. 文化习俗
- 语言、宗教、节日、禁忌

## 6. 经济体系
- 货币、贸易、资源

## 7. 关键地标
- 故事涉及的重要地点及其特征

要求：设定要具体、有细节、自洽，为写手提供丰富的创作素材。"""

        return await self.call_llm(prompt, self.SYSTEM_PROMPT, max_tokens=6000)
