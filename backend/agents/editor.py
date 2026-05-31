"""Editor Agent — 编辑审稿，检查一致性和质量"""
from agents.base import BaseAgent


class EditorAgent(BaseAgent):
    name = "editor"

    SYSTEM_PROMPT = """你是一位严谨的小说编辑。你的职责是：
1. 检查角色行为是否符合设定
2. 检查情节是否有逻辑漏洞
3. 检查世界观是否自洽
4. 检查文笔质量和节奏
5. 给出具体的修改建议

你很挑剔但公正，会指出问题也会肯定优点。"""

    async def review_chapter(
        self,
        chapter_number: int,
        chapter_content: str,
        chapter_plan: str,
        characters: str,
        world_setting: str,
        previous_summary: str,
    ) -> str:
        prompt = f"""请审阅第 {chapter_number} 章的内容，给出详细的编辑意见：

## 章节正文
{chapter_content[:6000]}

## 写作方案（对照用）
{chapter_plan[:2000]}

## 角色设定（对照用）
{characters[:2000]}

## 世界观（对照用）
{world_setting[:1000]}

## 前情提要（对照用）
{previous_summary[:500] if previous_summary else "第一章"}

请从以下维度评分（1-10）并给出意见：

### 一致性检查
- 角色行为一致性：X/10 — 评语
- 世界观一致性：X/10 — 评语
- 情节逻辑性：X/10 — 评语

### 质量评估
- 文笔质量：X/10 — 评语
- 节奏把控：X/10 — 评语
- 画面感：X/10 — 评语
- 对话质量：X/10 — 评语

### 总评
- 综合分数：X/10
- 主要优点：...
- 需要修改的问题：...
- 具体修改建议：...

### 结论
输出 "PASS" 或 "REVISE"，如果是 REVISE，附上具体修改指令。"""

        return await self.call_llm(prompt, self.SYSTEM_PROMPT, max_tokens=3000, temperature=0.3)

    async def revise_chapter(
        self,
        chapter_content: str,
        editor_feedback: str,
        chapter_plan: str,
        characters: str,
    ) -> str:
        """根据编辑意见修改章节"""
        prompt = f"""请根据编辑意见修改以下章节内容：

## 原文
{chapter_content}

## 编辑意见
{editor_feedback}

## 写作方案
{chapter_plan[:2000]}

## 角色参考
{characters[:1500]}

请输出修改后的完整章节正文。只输出正文，不要有任何说明文字。"""

        return await self.call_llm(prompt, self.SYSTEM_PROMPT, max_tokens=12000)
