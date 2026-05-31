"""Pipeline Orchestrator — 多 Agent 流水线调度器"""
import json
import asyncio
from typing import Optional, Callable, Awaitable
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import Novel, Chapter, Character, NovelStatus, ChapterStatus
from agents.director import DirectorAgent
from agents.worldbuilder import WorldbuilderAgent
from agents.character_designer import CharacterDesignerAgent
from agents.plot_master import PlotMasterAgent
from agents.writer import WriterAgent
from agents.editor import EditorAgent
from agents.summarizer import SummarizerAgent


class PipelineOrchestrator:
    """协调所有 Agent 的执行流程"""

    def __init__(self):
        self.director = DirectorAgent()
        self.worldbuilder = WorldbuilderAgent()
        self.character_designer = CharacterDesignerAgent()
        self.plot_master = PlotMasterAgent()
        self.writer = WriterAgent()
        self.editor = EditorAgent()
        self.summarizer = SummarizerAgent()
        self._progress_callback: Optional[Callable] = None

    def on_progress(self, callback: Callable[[int, str, str, float], Awaitable[None]]):
        """注册进度回调: callback(novel_id, step, detail, progress_percent)"""
        self._progress_callback = callback

    async def _notify(self, novel_id: int, step: str, detail: str, progress: float):
        if self._progress_callback:
            await self._progress_callback(novel_id, step, detail, progress)

    # ========== 阶段 1: 规划 ==========

    async def run_planning(self, db: AsyncSession, novel_id: int):
        """执行规划阶段：Director → Worldbuilder → Character Designer"""
        result = await db.execute(select(Novel).where(Novel.id == novel_id))
        novel = result.scalar_one()

        novel.status = NovelStatus.PLANNING
        await db.commit()

        # Step 1: Director 生成大纲
        await self._notify(novel_id, "director", "正在生成小说大纲...", 5)
        outline_json = await self.director.generate_outline(
            title=novel.title,
            genre=novel.genre,
            style=novel.style,
            synopsis=novel.synopsis,
            world_setting=novel.world_setting,
            target_chapters=novel.target_chapters,
            language=novel.language,
        )
        await self.director.log_action(db, novel_id, "generate_outline")

        # 清理 JSON（去掉可能的 markdown 代码块标记）
        outline_clean = outline_json.strip()
        if outline_clean.startswith("```"):
            outline_clean = outline_clean.split("\n", 1)[1]
        if outline_clean.endswith("```"):
            outline_clean = outline_clean.rsplit("```", 1)[0]
        outline_clean = outline_clean.strip()

        novel.outline = outline_clean
        await db.commit()

        # 解析大纲创建章节记录
        try:
            outline_data = json.loads(outline_clean)
            chapters_data = outline_data.get("chapters", [])
            for ch in chapters_data:
                chapter = Chapter(
                    novel_id=novel_id,
                    number=ch["number"],
                    title=ch.get("title", f"第{ch['number']}章"),
                    outline=ch.get("summary", ""),
                )
                db.add(chapter)
            novel.target_chapters = len(chapters_data)
            await db.commit()
        except (json.JSONDecodeError, KeyError) as e:
            await self.director.log_action(db, novel_id, "parse_outline", status="error", error_message=str(e))
            raise

        # Step 2: Worldbuilder 构建世界观
        await self._notify(novel_id, "worldbuilder", "正在构建世界观...", 15)
        world = await self.worldbuilder.build_world(
            title=novel.title,
            genre=novel.genre,
            style=novel.style,
            synopsis=novel.synopsis,
            outline=novel.outline,
        )
        novel.world_setting = world
        await self.worldbuilder.log_action(db, novel_id, "build_world")
        await db.commit()

        # Step 3: Character Designer 设计角色
        await self._notify(novel_id, "character", "正在设计角色...", 25)
        chars_json = await self.character_designer.design_characters(
            title=novel.title,
            genre=novel.genre,
            synopsis=novel.synopsis,
            outline=novel.outline,
            world_setting=novel.world_setting,
        )
        await self.character_designer.log_action(db, novel_id, "design_characters")

        # 解析并保存角色
        chars_clean = chars_json.strip()
        if chars_clean.startswith("```"):
            chars_clean = chars_clean.split("\n", 1)[1]
        if chars_clean.endswith("```"):
            chars_clean = chars_clean.rsplit("```", 1)[0]

        try:
            chars_data = json.loads(chars_clean.strip())
            for c in chars_data.get("characters", []):
                rels = json.dumps(c.get("relationships", []), ensure_ascii=False)
                character = Character(
                    novel_id=novel_id,
                    name=c["name"],
                    role=c.get("role", "supporting"),
                    description=f"{c.get('appearance', '')} {c.get('age', '')} {c.get('gender', '')}".strip(),
                    personality=c.get("personality", ""),
                    background=c.get("background", ""),
                    relationships=rels,
                    arc=c.get("arc", ""),
                )
                db.add(character)
            await db.commit()
        except (json.JSONDecodeError, KeyError) as e:
            await self.character_designer.log_action(db, novel_id, "parse_characters", status="error", error_message=str(e))

        novel.status = NovelStatus.PAUSED
        await db.commit()
        await self._notify(novel_id, "planning_complete", "规划阶段完成！", 30)

    # ========== 阶段 2: 逐章生成 ==========

    async def run_chapter(self, db: AsyncSession, novel_id: int, chapter_number: int):
        """生成单章：Plot → Writer → Editor → Summarizer"""
        result = await db.execute(select(Novel).where(Novel.id == novel_id))
        novel = result.scalar_one()

        result = await db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id, Chapter.number == chapter_number)
            .limit(1)
        )
        chapter = result.scalar_one_or_none()
        if not chapter:
            raise ValueError(f"Chapter {chapter_number} not found")

        # 获取角色信息
        result = await db.execute(select(Character).where(Character.novel_id == novel_id))
        characters = result.scalars().all()
        chars_text = "\n".join(
            f"- {c.name}（{c.role}）：{c.personality} | 背景：{c.background} | 弧线：{c.arc}"
            for c in characters
        )

        # 获取前一章摘要
        prev_summary = ""
        prev_content = ""
        if chapter_number > 1:
            result = await db.execute(
                select(Chapter)
                .where(Chapter.novel_id == novel_id, Chapter.number == chapter_number - 1)
                .limit(1)
            )
            prev_chapter = result.scalar_one_or_none()
            if prev_chapter:
                prev_summary = prev_chapter.summary or ""
                prev_content = prev_chapter.content or ""

        base_progress = 30 + (chapter_number / novel.target_chapters) * 65

        # Step 1: Plot Master 规划本章
        chapter.status = ChapterStatus.WRITING
        await db.commit()
        await self._notify(novel_id, "plot", f"规划第{chapter_number}章...", base_progress)

        plan = await self.plot_master.plan_chapter(
            novel_id=novel_id,
            chapter_number=chapter_number,
            chapter_outline=chapter.outline,
            characters=chars_text,
            world_setting=novel.world_setting,
            previous_summary=prev_summary,
            full_outline=novel.outline,
        )
        await self.plot_master.log_action(db, novel_id, f"plan_chapter_{chapter_number}", chapter.id)

        # Step 2: Writer 撰写正文
        await self._notify(novel_id, "writer", f"撰写第{chapter_number}章...", base_progress + 5)
        content = await self.writer.write_chapter(
            chapter_number=chapter_number,
            chapter_title=chapter.title,
            chapter_plan=plan,
            characters=chars_text,
            world_setting=novel.world_setting,
            previous_content=prev_content,
            previous_summary=prev_summary,
            language=novel.language,
        )
        chapter.content = content
        chapter.word_count = len(content)
        await self.writer.log_action(db, novel_id, f"write_chapter_{chapter_number}", chapter.id)
        await db.commit()

        # Step 3: Editor 审阅
        chapter.status = ChapterStatus.REVIEWING
        await db.commit()
        await self._notify(novel_id, "editor", f"审阅第{chapter_number}章...", base_progress + 10)

        review = await self.editor.review_chapter(
            chapter_number=chapter_number,
            chapter_content=content,
            chapter_plan=plan,
            characters=chars_text,
            world_setting=novel.world_setting,
            previous_summary=prev_summary,
        )
        chapter.editor_feedback = review
        await self.editor.log_action(db, novel_id, f"review_chapter_{chapter_number}", chapter.id)

        # 如果编辑要求修改，最多改 2 次
        max_revisions = 2
        while "REVISE" in review.upper() and chapter.revision_count < max_revisions:
            chapter.status = ChapterStatus.REVIEWING
            chapter.revision_count += 1
            await db.commit()
            await self._notify(
                novel_id, "editor",
                f"第{chapter_number}章第{chapter.revision_count}次修改...",
                base_progress + 12,
            )

            revised = await self.editor.revise_chapter(
                chapter_content=chapter.content,
                editor_feedback=review,
                chapter_plan=plan,
                characters=chars_text,
            )
            chapter.content = revised
            chapter.word_count = len(revised)
            await self.editor.log_action(db, novel_id, f"revise_chapter_{chapter_number}_v{chapter.revision_count}", chapter.id)

            # 重新审阅
            review = await self.editor.review_chapter(
                chapter_number=chapter_number,
                chapter_content=revised,
                chapter_plan=plan,
                characters=chars_text,
                world_setting=novel.world_setting,
                previous_summary=prev_summary,
            )
            chapter.editor_feedback = review
            await db.commit()

        # Step 4: Summarizer 生成摘要
        await self._notify(novel_id, "summarizer", f"生成第{chapter_number}章摘要...", base_progress + 15)
        summary = await self.summarizer.summarize_chapter(
            chapter_number=chapter_number,
            chapter_content=chapter.content,
            previous_summary=prev_summary,
        )
        chapter.summary = summary
        chapter.status = ChapterStatus.COMPLETED
        novel.current_chapter = chapter_number
        await self.summarizer.log_action(db, novel_id, f"summarize_chapter_{chapter_number}", chapter.id)
        await db.commit()

        await self._notify(novel_id, f"chapter_{chapter_number}_done", f"第{chapter_number}章完成！", base_progress + 18)

    # ========== 全流程 ==========

    async def run_full_pipeline(self, db: AsyncSession, novel_id: int):
        """执行完整流程：规划 → 逐章生成"""
        try:
            # 规划阶段
            await self.run_planning(db, novel_id)

            # 逐章生成
            result = await db.execute(select(Novel).where(Novel.id == novel_id))
            novel = result.scalar_one()
            novel.status = NovelStatus.GENERATING
            await db.commit()

            for ch_num in range(1, novel.target_chapters + 1):
                await self.run_chapter(db, novel_id, ch_num)

            novel.status = NovelStatus.COMPLETED
            await db.commit()
            await self._notify(novel_id, "completed", "🎉 全书生成完成！", 100)

        except Exception as e:
            result = await db.execute(select(Novel).where(Novel.id == novel_id))
            novel = result.scalar_one()
            novel.status = NovelStatus.ERROR
            await db.commit()
            await self._notify(novel_id, "error", f"错误：{str(e)}", -1)
            raise


# 全局单例
pipeline = PipelineOrchestrator()
