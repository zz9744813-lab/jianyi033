"""Agent 流水线控制 API"""
import asyncio
import json
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import get_db, async_session
from models import Novel, NovelStatus
from agents.orchestrator import pipeline
from config import settings, AgentConfig

router = APIRouter(prefix="/api/pipeline", tags=["pipeline"])

# 全局进度存储（简单方案，生产可换 Redis）
_progress: dict[int, dict] = {}


async def _progress_callback(novel_id: int, step: str, detail: str, progress: float):
    _progress[novel_id] = {
        "step": step,
        "detail": detail,
        "progress": progress,
    }


pipeline.on_progress(_progress_callback)


def _run_in_background(coro):
    """在后台运行异步任务"""
    loop = asyncio.get_event_loop()
    loop.create_task(coro)


@router.post("/plan/{novel_id}")
async def start_planning(novel_id: int, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    """启动规划阶段（Director → Worldbuilder → Character Designer）"""
    result = await db.execute(select(Novel).where(Novel.id == novel_id))
    novel = result.scalar_one_or_none()
    if not novel:
        raise HTTPException(404, "Novel not found")
    if novel.status not in (NovelStatus.DRAFT, NovelStatus.PAUSED, NovelStatus.ERROR):
        raise HTTPException(400, f"Novel status is {novel.status.value}, cannot start planning")

    async def _run():
        async with async_session() as db:
            await pipeline.run_planning(db, novel_id)

    background_tasks.add_task(_run)
    return {"message": "Planning started", "novel_id": novel_id}


@router.post("/generate/{novel_id}")
async def start_generation(novel_id: int, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    """启动全流程（规划 + 逐章生成）"""
    result = await db.execute(select(Novel).where(Novel.id == novel_id))
    novel = result.scalar_one_or_none()
    if not novel:
        raise HTTPException(404, "Novel not found")

    async def _run():
        async with async_session() as db:
            await pipeline.run_full_pipeline(db, novel_id)

    background_tasks.add_task(_run)
    return {"message": "Full pipeline started", "novel_id": novel_id}


@router.post("/generate-chapter/{novel_id}/{chapter_number}")
async def generate_single_chapter(
    novel_id: int, chapter_number: int, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)
):
    """生成单个章节"""
    result = await db.execute(select(Novel).where(Novel.id == novel_id))
    novel = result.scalar_one_or_none()
    if not novel:
        raise HTTPException(404, "Novel not found")

    async def _run():
        async with async_session() as db:
            await pipeline.run_chapter(db, novel_id, chapter_number)

    background_tasks.add_task(_run)
    return {"message": f"Generating chapter {chapter_number}", "novel_id": novel_id}


@router.get("/progress/{novel_id}")
async def get_progress(novel_id: int, db: AsyncSession = Depends(get_db)):
    """获取流水线进度"""
    result = await db.execute(select(Novel).where(Novel.id == novel_id))
    novel = result.scalar_one_or_none()
    if not novel:
        raise HTTPException(404, "Novel not found")

    progress = _progress.get(novel_id, {"step": "idle", "detail": "", "progress": 0})
    return {
        "novel_id": novel_id,
        "status": novel.status.value,
        "current_chapter": novel.current_chapter,
        "target_chapters": novel.target_chapters,
        **progress,
    }


# ========== Agent Config ==========

@router.get("/agents/config")
async def list_agent_configs():
    """列出所有 Agent 的配置"""
    agent_names = ["director", "worldbuilder", "character", "plot", "writer", "editor", "summarizer"]
    configs = []
    for name in agent_names:
        cfg = settings.get_agent_config(name)
        configs.append({
            "name": name,
            "api_base": cfg.api_base,
            "model": cfg.model,
            "temperature": cfg.temperature,
            "has_api_key": bool(cfg.api_key),
        })
    return configs
