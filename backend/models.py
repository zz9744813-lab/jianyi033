"""SQLAlchemy 数据模型"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database import Base


class NovelStatus(str, enum.Enum):
    DRAFT = "draft"
    PLANNING = "planning"
    GENERATING = "generating"
    PAUSED = "paused"
    COMPLETED = "completed"
    ERROR = "error"


class ChapterStatus(str, enum.Enum):
    PENDING = "pending"
    WRITING = "writing"
    REVIEWING = "reviewing"
    REVISING = "revising"
    COMPLETED = "completed"
    ERROR = "error"


class AgentName(str, enum.Enum):
    DIRECTOR = "director"
    WORLDBUILDER = "worldbuilder"
    CHARACTER = "character"
    PLOT = "plot"
    WRITER = "writer"
    EDITOR = "editor"
    SUMMARIZER = "summarizer"


class Novel(Base):
    __tablename__ = "novels"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    genre = Column(String(100), default="")
    style = Column(String(100), default="")
    language = Column(String(20), default="中文")
    synopsis = Column(Text, default="")
    world_setting = Column(Text, default="")
    outline = Column(Text, default="")
    target_chapters = Column(Integer, default=20)
    status = Column(SAEnum(NovelStatus), default=NovelStatus.DRAFT)
    current_chapter = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    chapters = relationship("Chapter", back_populates="novel", cascade="all, delete-orphan")
    characters = relationship("Character", back_populates="novel", cascade="all, delete-orphan")
    logs = relationship("AgentLog", back_populates="novel", cascade="all, delete-orphan")


class Chapter(Base):
    __tablename__ = "chapters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    novel_id = Column(Integer, ForeignKey("novels.id"), nullable=False)
    number = Column(Integer, nullable=False)
    title = Column(String(200), default="")
    outline = Column(Text, default="")
    content = Column(Text, default="")
    summary = Column(Text, default="")
    word_count = Column(Integer, default=0)
    status = Column(SAEnum(ChapterStatus), default=ChapterStatus.PENDING)
    editor_feedback = Column(Text, default="")
    revision_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    novel = relationship("Novel", back_populates="chapters")


class Character(Base):
    __tablename__ = "characters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    novel_id = Column(Integer, ForeignKey("novels.id"), nullable=False)
    name = Column(String(100), nullable=False)
    role = Column(String(50), default="supporting")  # protagonist / antagonist / supporting
    description = Column(Text, default="")
    personality = Column(Text, default="")
    background = Column(Text, default="")
    relationships = Column(Text, default="")  # JSON
    arc = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    novel = relationship("Novel", back_populates="characters")


class AgentLog(Base):
    __tablename__ = "agent_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    novel_id = Column(Integer, ForeignKey("novels.id"), nullable=False)
    chapter_id = Column(Integer, ForeignKey("chapters.id"), nullable=True)
    agent_name = Column(String(50), nullable=False)
    action = Column(String(100), default="")
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    duration_seconds = Column(Float, default=0)
    model_used = Column(String(100), default="")
    status = Column(String(20), default="success")
    error_message = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    novel = relationship("Novel", back_populates="logs")
