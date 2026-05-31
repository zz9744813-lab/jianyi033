"""Pydantic 请求/响应模型"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ========== Novel ==========

class NovelCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    genre: str = ""
    style: str = ""
    language: str = "中文"
    synopsis: str = ""
    world_setting: str = ""
    target_chapters: int = Field(default=20, ge=1, le=200)
    # 可选：初始角色设定
    initial_characters: str = ""


class NovelResponse(BaseModel):
    id: int
    title: str
    genre: str
    style: str
    language: str
    synopsis: str
    world_setting: str
    outline: str
    target_chapters: int
    status: str
    current_chapter: int
    chapter_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class NovelListResponse(BaseModel):
    novels: List[NovelResponse]
    total: int


# ========== Chapter ==========

class ChapterResponse(BaseModel):
    id: int
    novel_id: int
    number: int
    title: str
    outline: str
    content: str
    summary: str
    word_count: int
    status: str
    editor_feedback: str
    revision_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChapterEdit(BaseModel):
    content: Optional[str] = None
    title: Optional[str] = None


# ========== Character ==========

class CharacterResponse(BaseModel):
    id: int
    novel_id: int
    name: str
    role: str
    description: str
    personality: str
    background: str
    relationships: str
    arc: str
    created_at: datetime

    class Config:
        from_attributes = True


# ========== Agent Log ==========

class AgentLogResponse(BaseModel):
    id: int
    novel_id: int
    chapter_id: Optional[int]
    agent_name: str
    action: str
    input_tokens: int
    output_tokens: int
    duration_seconds: float
    model_used: str
    status: str
    error_message: str
    created_at: datetime

    class Config:
        from_attributes = True


# ========== Pipeline Control ==========

class PipelineStartRequest(BaseModel):
    """启动全流程"""
    novel_id: int


class PipelineStepRequest(BaseModel):
    """单步执行"""
    novel_id: int
    agent_name: str
    chapter_number: Optional[int] = None


class PipelineStatusResponse(BaseModel):
    novel_id: int
    status: str
    current_step: str
    current_chapter: int
    total_chapters: int
    progress_percent: float
    last_agent: str
    last_action: str


# ========== Agent Config ==========

class AgentConfigResponse(BaseModel):
    name: str
    api_base: str
    model: str
    temperature: float
    has_api_key: bool


class AgentConfigUpdate(BaseModel):
    api_base: Optional[str] = None
    api_key: Optional[str] = None
    model: Optional[str] = None
    temperature: Optional[float] = None
