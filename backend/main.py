"""AutoNovel — 多 Agent 协作自动写小说系统"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import init_db
from api.novels import router as novels_router
from api.agents import router as agents_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="AutoNovel",
    description="多 Agent 协作自动写小说系统",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(novels_router)
app.include_router(agents_router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "AutoNovel"}
