"use client";
import { useEffect, useState, useCallback } from "react";
import { useParams } from "next/navigation";
import { api, Novel, Chapter, Character, PipelineProgress, AgentLog } from "@/lib/api";

const STATUS_LABELS: Record<string, string> = {
  draft: "草稿", planning: "规划中", generating: "生成中",
  paused: "已暂停", completed: "已完成", error: "出错",
};

const CHAPTER_STATUS: Record<string, string> = {
  pending: "待写", writing: "写作中", reviewing: "审阅中",
  completed: "已完成", error: "出错",
};

export default function NovelDetail() {
  const { id } = useParams();
  const novelId = parseInt(id as string);
  const [novel, setNovel] = useState<Novel | null>(null);
  const [chapters, setChapters] = useState<Chapter[]>([]);
  const [characters, setCharacters] = useState<Character[]>([]);
  const [logs, setLogs] = useState<AgentLog[]>([]);
  const [progress, setProgress] = useState<PipelineProgress | null>(null);
  const [activeTab, setActiveTab] = useState<"chapters" | "characters" | "outline" | "logs">("chapters");

  const refresh = useCallback(async () => {
    const [n, ch, cr, l] = await Promise.all([
      api.getNovel(novelId),
      api.listChapters(novelId),
      api.listCharacters(novelId),
      api.listLogs(novelId),
    ]);
    setNovel(n);
    setChapters(ch);
    setCharacters(cr);
    setLogs(l);
  }, [novelId]);

  useEffect(() => { refresh(); }, [refresh]);

  // Poll progress when generating
  useEffect(() => {
    if (!novel || (novel.status !== "generating" && novel.status !== "planning")) return;
    const timer = setInterval(async () => {
      try {
        const p = await api.getProgress(novelId);
        setProgress(p);
        if (p.status === "completed" || p.status === "error" || p.status === "paused") {
          clearInterval(timer);
          refresh();
        }
      } catch {}
    }, 3000);
    return () => clearInterval(timer);
  }, [novel?.status, novelId, refresh]);

  const handleStartPlanning = async () => {
    await api.startPlanning(novelId);
    setTimeout(refresh, 1000);
  };

  const handleStartGeneration = async () => {
    await api.startGeneration(novelId);
    setTimeout(refresh, 1000);
  };

  const handleGenerateChapter = async (num: number) => {
    await api.generateChapter(novelId, num);
    setTimeout(refresh, 1000);
  };

  if (!novel) return <div className="text-center py-20 text-[var(--text-dim)]">加载中...</div>;

  const canPlan = novel.status === "draft" || novel.status === "paused" || novel.status === "error";
  const canGenerate = novel.status === "paused" && chapters.length > 0;

  return (
    <div>
      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <h1 className="text-3xl font-bold">{novel.title}</h1>
            <span className={`status-${novel.status} text-sm font-medium`}>
              {STATUS_LABELS[novel.status]}
            </span>
          </div>
          <div className="flex gap-2">
            {novel.genre && <span className="text-xs bg-[var(--accent)]/20 text-[var(--accent)] px-2 py-1 rounded">{novel.genre}</span>}
            {novel.style && <span className="text-xs bg-[var(--surface-hover)] px-2 py-1 rounded text-[var(--text-dim)]">{novel.style}</span>}
            <span className="text-xs text-[var(--text-dim)]">{novel.target_chapters} 章目标</span>
          </div>
        </div>
        <div className="flex gap-2">
          {canPlan && (
            <button onClick={handleStartPlanning} className="btn btn-primary">
              🧠 AI 规划
            </button>
          )}
          {canGenerate && (
            <button onClick={handleStartGeneration} className="btn btn-primary">
              🚀 全自动生成
            </button>
          )}
        </div>
      </div>

      {/* Progress */}
      {progress && (novel.status === "generating" || novel.status === "planning") && (
        <div className="card mb-6">
          <div className="flex items-center justify-between mb-2">
            <span className="font-medium">⏳ {progress.detail}</span>
            <span className="text-sm text-[var(--text-dim)]">
              {progress.current_chapter}/{progress.target_chapters} 章
            </span>
          </div>
          <div className="w-full h-3 bg-dark-800 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-[var(--accent)] to-[var(--success)] rounded-full transition-all duration-500"
              style={{ width: `${Math.max(progress.progress, 2)}%` }}
            />
          </div>
          <div className="mt-2 text-xs text-[var(--text-dim)]">
            当前 Agent: <span className={`agent-badge agent-${progress.step}`}>{progress.step}</span>
          </div>
        </div>
      )}

      {/* Synopsis */}
      {novel.synopsis && (
        <div className="card mb-6">
          <h3 className="font-medium mb-2 text-[var(--text-dim)]">故事概要</h3>
          <p className="text-sm leading-relaxed">{novel.synopsis}</p>
        </div>
      )}

      {/* Tabs */}
      <div className="flex gap-1 mb-6 border-b border-[var(--border)]">
        {(["chapters", "characters", "outline", "logs"] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-3 text-sm font-medium border-b-2 transition ${
              activeTab === tab
                ? "border-[var(--accent)] text-[var(--accent)]"
                : "border-transparent text-[var(--text-dim)] hover:text-[var(--text)]"
            }`}
          >
            {tab === "chapters" && `📖 章节 (${chapters.length})`}
            {tab === "characters" && `👥 角色 (${characters.length})`}
            {tab === "outline" && "📋 大纲"}
            {tab === "logs" && "📊 Agent 日志"}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === "chapters" && (
        <div className="space-y-3">
          {chapters.length === 0 ? (
            <div className="text-center py-12 text-[var(--text-dim)]">
              还没有章节，请先点击「AI 规划」生成大纲
            </div>
          ) : (
            chapters.map((ch) => (
              <div key={ch.id} className="card flex items-center justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <span className="text-[var(--text-dim)] text-sm">第{ch.number}章</span>
                    <span className="font-medium">{ch.title}</span>
                    <span className={`text-xs px-2 py-0.5 rounded ${
                      ch.status === "completed" ? "bg-[var(--success)]/20 text-[var(--success)]" :
                      ch.status === "writing" ? "bg-[var(--accent)]/20 text-[var(--accent)]" :
                      "bg-[var(--surface-hover)] text-[var(--text-dim)]"
                    }`}>
                      {CHAPTER_STATUS[ch.status]}
                    </span>
                  </div>
                  {ch.content && (
                    <p className="text-sm text-[var(--text-dim)] mt-1 line-clamp-1">
                      {ch.content.substring(0, 80)}...
                    </p>
                  )}
                </div>
                <div className="flex items-center gap-3 ml-4">
                  {ch.word_count > 0 && (
                    <span className="text-xs text-[var(--text-dim)]">{ch.word_count} 字</span>
                  )}
                  {ch.status === "completed" && (
                    <a
                      href={`/novel/${novelId}/chapter/${ch.number}`}
                      className="btn btn-secondary text-sm py-1 px-3"
                    >
                      阅读
                    </a>
                  )}
                  {ch.status === "pending" && canGenerate && (
                    <button
                      onClick={() => handleGenerateChapter(ch.number)}
                      className="btn btn-primary text-sm py-1 px-3"
                    >
                      生成
                    </button>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {activeTab === "characters" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {characters.length === 0 ? (
            <div className="text-center py-12 text-[var(--text-dim)] col-span-2">还没有角色，AI 规划后自动生成</div>
          ) : (
            characters.map((c) => (
              <div key={c.id} className="card">
                <div className="flex items-center gap-2 mb-2">
                  <span className="font-bold text-lg">{c.name}</span>
                  <span className={`agent-badge agent-${
                    c.role === "protagonist" ? "writer" : c.role === "antagonist" ? "plot" : "character"
                  }`}>{c.role}</span>
                </div>
                <p className="text-sm text-[var(--text-dim)] mb-2">{c.personality}</p>
                <p className="text-sm">{c.background}</p>
                {c.arc && <p className="text-sm text-[var(--accent)] mt-2">成长弧线: {c.arc}</p>}
              </div>
            ))
          )}
        </div>
      )}

      {activeTab === "outline" && (
        <div className="card">
          {novel.outline ? (
            <pre className="text-sm whitespace-pre-wrap leading-relaxed">{novel.outline}</pre>
          ) : (
            <div className="text-center py-12 text-[var(--text-dim)]">还没有大纲，请先点击「AI 规划」</div>
          )}
        </div>
      )}

      {activeTab === "logs" && (
        <div className="space-y-2">
          {logs.length === 0 ? (
            <div className="text-center py-12 text-[var(--text-dim)]">暂无日志</div>
          ) : (
            logs.map((log) => (
              <div key={log.id} className="card py-3 px-4 flex items-center gap-4">
                <span className={`agent-badge agent-${log.agent_name}`}>{log.agent_name}</span>
                <span className="text-sm flex-1">{log.action}</span>
                <span className="text-xs text-[var(--text-dim)]">{log.model_used}</span>
                <span className="text-xs text-[var(--text-dim)]">{log.duration_seconds.toFixed(1)}s</span>
                <span className={`text-xs ${log.status === "success" ? "text-[var(--success)]" : "text-[var(--error)]"}`}>
                  {log.status}
                </span>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
