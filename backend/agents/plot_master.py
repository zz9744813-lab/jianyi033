"""Plot Master Agent — 剧情规划师，负责细化每章的具体剧情"""
from agents.base import BaseAgent


class PlotMasterAgent(BaseAgent):
    name = "plot"

    SYSTEM_PROMPT = """你是一位剧情规划大师。你的职责是：
1. 根据总大纲，为每一章规划详细的场景和情节推进
2. 确保每章有明确的开头、发展、高潮（或小高潮）、结尾
3. 控制节奏，张弛有度
4. 注意伏笔的埋设和回收
5. 保持角色行为的一致性"""

    async def plan_chapter(
        self,
        novel_id: int,
        chapter_number: int,
        chapter_outline: str,
        characters: str,
        world_setting: str,
        previous_summary: str,
        full_outline: str,
    ) -> str:
        prompt = f"""请为第 {chapter_number} 章规划详细的写作方案：

## 章节大纲
{chapter_outline}

## 角色表
{characters[:2000]}

## 世界观
{world_setting[:1000]}

## 前情提要
{previous_summary if previous_summary else "这是第一章，无前情。"}

## 总大纲参考
{full_outline[:1500]}

请输出详细的写作方案：

### 场景规划
- 场景1：地点 | 人物 | 事件 | 目的
- 场景2：...

### 情节要点
- 核心冲突是什么
- 如何推进主线
- 是否有伏笔需要埋设/回收

### 角色行动
- 每个出场角色在本章的具体行动和动机

### 情绪曲线
- 开头情绪 → 发展 → 高潮 → 结尾

### 写作注意
- 需要避免的问题
- 需要呼应的前文细节"""

        return await self.call_llm(prompt, self.SYSTEM_PROMPT, max_tokens=4000)
