"""小说 CRUD API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from database import get_db
from models import Novel, Chapter, Character, AgentLog
from schemas import (
    NovelCreate, NovelResponse, NovelListResponse,
    ChapterResponse, ChapterEdit, CharacterResponse, AgentLogResponse,
)

router = APIRouter(prefix="/api/novels", tags=["novels"])


@router.get("", response_model=NovelListResponse)
async def list_novels(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Novel).order_by(Novel.updated_at.desc()))
    novels = result.scalars().all()

    novel_responses = []
    for n in novels:
        count_result = await db.execute(
            select(func.count()).select_from(Chapter).where(Chapter.novel_id == n.id)
        )
        chapter_count = count_result.scalar() or 0
        resp = NovelResponse(
            id=n.id, title=n.title, genre=n.genre, style=n.style,
            language=n.language, synopsis=n.synopsis, world_setting=n.world_setting,
            outline=n.outline, target_chapters=n.target_chapters, status=n.status.value,
            current_chapter=n.current_chapter, chapter_count=chapter_count,
            created_at=n.created_at, updated_at=n.updated_at,
        )
        novel_responses.append(resp)

    return NovelListResponse(novels=novel_responses, total=len(novel_responses))


@router.post("", response_model=NovelResponse)
async def create_novel(data: NovelCreate, db: AsyncSession = Depends(get_db)):
    novel = Novel(
        title=data.title,
        genre=data.genre,
        style=data.style,
        language=data.language,
        synopsis=data.synopsis,
        world_setting=data.world_setting,
        target_chapters=data.target_chapters,
    )
    db.add(novel)
    await db.commit()
    await db.refresh(novel)

    return NovelResponse(
        id=novel.id, title=novel.title, genre=novel.genre, style=novel.style,
        language=novel.language, synopsis=novel.synopsis, world_setting=novel.world_setting,
        outline=novel.outline, target_chapters=novel.target_chapters, status=novel.status.value,
        current_chapter=novel.current_chapter, chapter_count=0,
        created_at=novel.created_at, updated_at=novel.updated_at,
    )


@router.get("/{novel_id}", response_model=NovelResponse)
async def get_novel(novel_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Novel).where(Novel.id == novel_id))
    novel = result.scalar_one_or_none()
    if not novel:
        raise HTTPException(404, "Novel not found")

    count_result = await db.execute(
        select(func.count()).select_from(Chapter).where(Chapter.novel_id == novel_id)
    )
    chapter_count = count_result.scalar() or 0

    return NovelResponse(
        id=novel.id, title=novel.title, genre=novel.genre, style=novel.style,
        language=novel.language, synopsis=novel.synopsis, world_setting=novel.world_setting,
        outline=novel.outline, target_chapters=novel.target_chapters, status=novel.status.value,
        current_chapter=novel.current_chapter, chapter_count=chapter_count,
        created_at=novel.created_at, updated_at=novel.updated_at,
    )


@router.delete("/{novel_id}")
async def delete_novel(novel_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Novel).where(Novel.id == novel_id))
    novel = result.scalar_one_or_none()
    if not novel:
        raise HTTPException(404, "Novel not found")
    await db.delete(novel)
    await db.commit()
    return {"ok": True}


# ========== Chapters ==========

@router.get("/{novel_id}/chapters", response_model=list[ChapterResponse])
async def list_chapters(novel_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Chapter).where(Chapter.novel_id == novel_id).order_by(Chapter.number)
    )
    chapters = result.scalars().all()
    return chapters


@router.get("/{novel_id}/chapters/{chapter_number}", response_model=ChapterResponse)
async def get_chapter(novel_id: int, chapter_number: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Chapter)
        .where(Chapter.novel_id == novel_id, Chapter.number == chapter_number)
        .limit(1)
    )
    chapter = result.scalar_one_or_none()
    if not chapter:
        raise HTTPException(404, "Chapter not found")
    return chapter


@router.put("/{novel_id}/chapters/{chapter_number}", response_model=ChapterResponse)
async def edit_chapter(
    novel_id: int, chapter_number: int, data: ChapterEdit, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Chapter)
        .where(Chapter.novel_id == novel_id, Chapter.number == chapter_number)
        .limit(1)
    )
    chapter = result.scalar_one_or_none()
    if not chapter:
        raise HTTPException(404, "Chapter not found")

    if data.content is not None:
        chapter.content = data.content
        chapter.word_count = len(data.content)
    if data.title is not None:
        chapter.title = data.title
    await db.commit()
    await db.refresh(chapter)
    return chapter


# ========== Characters ==========

@router.get("/{novel_id}/characters", response_model=list[CharacterResponse])
async def list_characters(novel_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Character).where(Character.novel_id == novel_id))
    return result.scalars().all()


# ========== Agent Logs ==========

@router.get("/{novel_id}/logs", response_model=list[AgentLogResponse])
async def list_logs(novel_id: int, limit: int = 50, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AgentLog)
        .where(AgentLog.novel_id == novel_id)
        .order_by(AgentLog.created_at.desc())
        .limit(limit)
    )
    return result.scalars().all()
