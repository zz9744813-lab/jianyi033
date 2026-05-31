"use client";
import { useEffect, useState } from "react";
import { api, Novel } from "@/lib/api";

const STATUS_LABELS: Record<string, string> = {
  draft: "草稿",
  planning: "规划中",
  generating: "生成中",
  paused: "已暂停",
  completed: "已完成",
  error: "出错",
};

export default function Dashboard() {
  const [novels, setNovels] = useState<Novel[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.listNovels().then((r) => setNovels(r.novels)).finally(() => setLoading(false));
  }, []);

  const handleDelete = async (id: number, title: string) => {
    if (!confirm(`确定删除「${title}」？`)) return;
    await api.deleteNovel(id);
    setNovels((prev) => prev.filter((n) => n.id !== id));
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold">📚 我的小说</h1>
          <p className="text-[var(--text-dim)] mt-1">多 Agent 协作，全自动写小说</p>
        </div>
        <a href="/novel/new" className="btn btn-primary">
          + 新建小说
        </a>
      </div>

      {loading ? (
        <div className="text-center py-20 text-[var(--text-dim)]">加载中...</div>
      ) : novels.length === 0 ? (
        <div className="text-center py-20">
          <p className="text-5xl mb-4">📝</p>
          <p className="text-[var(--text-dim)] text-lg">还没有小说，点击上方按钮开始创作</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {novels.map((novel) => (
            <div key={novel.id} className="card group">
              <div className="flex items-start justify-between mb-3">
                <h2 className="text-lg font-bold truncate flex-1">{novel.title}</h2>
                <span className={`status-${novel.status} text-sm font-medium ml-2`}>
                  {STATUS_LABELS[novel.status] || novel.status}
                </span>
              </div>

              <div className="flex gap-2 mb-3">
                {novel.genre && (
                  <span className="text-xs bg-[var(--accent)]/20 text-[var(--accent)] px-2 py-1 rounded">
                    {novel.genre}
                  </span>
                )}
                {novel.style && (
                  <span className="text-xs bg-[var(--surface-hover)] px-2 py-1 rounded text-[var(--text-dim)]">
                    {novel.style}
                  </span>
                )}
              </div>

              {novel.synopsis && (
                <p className="text-sm text-[var(--text-dim)] mb-4 line-clamp-2">{novel.synopsis}</p>
              )}

              <div className="flex items-center justify-between">
                <div className="text-sm text-[var(--text-dim)]">
                  {novel.status === "generating" || novel.status === "completed" ? (
                    <span>
                      进度: {novel.current_chapter}/{novel.target_chapters} 章
                    </span>
                  ) : (
                    <span>目标: {novel.target_chapters} 章</span>
                  )}
                </div>
                <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition">
                  <a
                    href={`/novel/${novel.id}`}
                    className="btn btn-secondary text-sm py-1 px-3"
                  >
                    查看
                  </a>
                  <button
                    onClick={() => handleDelete(novel.id, novel.title)}
                    className="btn text-sm py-1 px-3 bg-[var(--error)]/20 text-[var(--error)] hover:bg-[var(--error)]/30"
                  >
                    删除
                  </button>
                </div>
              </div>

              {/* Progress bar */}
              {(novel.status === "generating" || novel.status === "completed") && (
                <div className="mt-4">
                  <div className="w-full h-2 bg-dark-800 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-[var(--accent)] to-[var(--success)] rounded-full transition-all"
                      style={{
                        width: `${(novel.current_chapter / novel.target_chapters) * 100}%`,
                      }}
                    />
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
