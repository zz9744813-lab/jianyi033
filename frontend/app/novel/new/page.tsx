"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";

export default function NewNovel() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    title: "",
    genre: "",
    style: "",
    synopsis: "",
    world_setting: "",
    target_chapters: 20,
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.title.trim()) return alert("请输入标题");
    setLoading(true);
    try {
      const novel = await api.createNovel(form);
      router.push(`/novel/${novel.id}`);
    } catch (err: any) {
      alert("创建失败: " + err.message);
    } finally {
      setLoading(false);
    }
  };

  const update = (key: string, value: string | number) =>
    setForm((prev) => ({ ...prev, [key]: value }));

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-3xl font-bold mb-8">✍️ 新建小说</h1>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label className="block text-sm font-medium mb-2">小说标题 *</label>
          <input
            type="text"
            value={form.title}
            onChange={(e) => update("title", e.target.value)}
            placeholder="例如：星海征途"
            className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-lg px-4 py-3 text-[var(--text)] focus:border-[var(--accent)] focus:outline-none"
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium mb-2">题材</label>
            <select
              value={form.genre}
              onChange={(e) => update("genre", e.target.value)}
              className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-lg px-4 py-3 text-[var(--text)] focus:border-[var(--accent)] focus:outline-none"
            >
              <option value="">选择题材</option>
              <option value="玄幻">玄幻</option>
              <option value="仙侠">仙侠</option>
              <option value="都市">都市</option>
              <option value="科幻">科幻</option>
              <option value="言情">言情</option>
              <option value="悬疑">悬疑</option>
              <option value="历史">历史</option>
              <option value="武侠">武侠</option>
              <option value="奇幻">奇幻</option>
              <option value="末日">末日</option>
              <option value="游戏">游戏</option>
              <option value="军事">军事</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium mb-2">风格</label>
            <select
              value={form.style}
              onChange={(e) => update("style", e.target.value)}
              className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-lg px-4 py-3 text-[var(--text)] focus:border-[var(--accent)] focus:outline-none"
            >
              <option value="">选择风格</option>
              <option value="爽文">爽文</option>
              <option value="严肃文学">严肃文学</option>
              <option value="轻松幽默">轻松幽默</option>
              <option value="暗黑">暗黑</option>
              <option value="热血">热血</option>
              <option value="细腻">细腻</option>
              <option value="史诗">史诗</option>
            </select>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">故事概要</label>
          <textarea
            value={form.synopsis}
            onChange={(e) => update("synopsis", e.target.value)}
            placeholder="描述你的故事核心想法，AI 会据此展开..."
            rows={4}
            className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-lg px-4 py-3 text-[var(--text)] focus:border-[var(--accent)] focus:outline-none resize-none"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">世界观设定（可选）</label>
          <textarea
            value={form.world_setting}
            onChange={(e) => update("world_setting", e.target.value)}
            placeholder="已有世界观设定可填写，留空则由 AI 自动构建"
            rows={3}
            className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-lg px-4 py-3 text-[var(--text)] focus:border-[var(--accent)] focus:outline-none resize-none"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">目标章节数</label>
          <input
            type="number"
            value={form.target_chapters}
            onChange={(e) => update("target_chapters", parseInt(e.target.value) || 20)}
            min={1}
            max={200}
            className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-lg px-4 py-3 text-[var(--text)] focus:border-[var(--accent)] focus:outline-none"
          />
        </div>

        <div className="flex gap-4 pt-4">
          <button
            type="submit"
            disabled={loading}
            className="btn btn-primary flex-1 py-3 text-lg disabled:opacity-50"
          >
            {loading ? "创建中..." : "🚀 创建小说"}
          </button>
          <a href="/" className="btn btn-secondary py-3 px-8">
            取消
          </a>
        </div>
      </form>
    </div>
  );
}
