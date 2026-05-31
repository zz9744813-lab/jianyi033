"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { api, Chapter } from "@/lib/api";

export default function ChapterView() {
  const { id, number } = useParams();
  const novelId = parseInt(id as string);
  const chapterNum = parseInt(number as string);
  const [chapter, setChapter] = useState<Chapter | null>(null);
  const [editing, setEditing] = useState(false);
  const [editContent, setEditContent] = useState("");

  useEffect(() => {
    api.getChapter(novelId, chapterNum).then((ch) => {
      setChapter(ch);
      setEditContent(ch.content);
    });
  }, [novelId, chapterNum]);

  const handleSave = async () => {
    const updated = await api.editChapter(novelId, chapterNum, { content: editContent });
    setChapter(updated);
    setEditing(false);
  };

  if (!chapter) return <div className="text-center py-20 text-[var(--text-dim)]">加载中...</div>;

  return (
    <div className="max-w-3xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <a href={`/novel/${novelId}`} className="text-sm text-[var(--accent)] hover:underline mb-2 inline-block">
            ← 返回小说
          </a>
          <h1 className="text-2xl font-bold">
            第{chapter.number}章 {chapter.title}
          </h1>
          <div className="flex gap-4 text-sm text-[var(--text-dim)] mt-1">
            <span>{chapter.word_count} 字</span>
            {chapter.revision_count > 0 && <span>修改 {chapter.revision_count} 次</span>}
          </div>
        </div>
        <div className="flex gap-2">
          {editing ? (
            <>
              <button onClick={handleSave} className="btn btn-primary text-sm">保存</button>
              <button onClick={() => { setEditing(false); setEditContent(chapter.content); }} className="btn btn-secondary text-sm">取消</button>
            </>
          ) : (
            <button onClick={() => setEditing(true)} className="btn btn-secondary text-sm">✏️ 编辑</button>
          )}
        </div>
      </div>

      {editing ? (
        <textarea
          value={editContent}
          onChange={(e) => setEditContent(e.target.value)}
          className="w-full min-h-[600px] bg-[var(--surface)] border border-[var(--border)] rounded-lg px-6 py-4 text-[var(--text)] leading-relaxed focus:border-[var(--accent)] focus:outline-none resize-y"
        />
      ) : (
        <div className="card">
          <div className="prose prose-invert max-w-none leading-relaxed text-[var(--text)]">
            {chapter.content.split("\n").map((para, i) => (
              <p key={i} className="mb-4 leading-8">{para}</p>
            ))}
          </div>
        </div>
      )}

      {/* Editor feedback */}
      {chapter.editor_feedback && (
        <div className="card mt-6">
          <h3 className="font-medium mb-3 text-[var(--accent)]">📝 编辑审阅意见</h3>
          <div className="text-sm leading-relaxed whitespace-pre-wrap text-[var(--text-dim)]">
            {chapter.editor_feedback}
          </div>
        </div>
      )}

      {/* Summary */}
      {chapter.summary && (
        <div className="card mt-6">
          <h3 className="font-medium mb-3 text-[var(--success)]">📌 章节摘要</h3>
          <div className="text-sm leading-relaxed whitespace-pre-wrap text-[var(--text-dim)]">
            {chapter.summary}
          </div>
        </div>
      )}
    </div>
  );
}
