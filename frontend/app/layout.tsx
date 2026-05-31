import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AutoNovel — 多 Agent 协作写小说",
  description: "AI 多 Agent 流水线自动写小说系统",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body className="min-h-screen">
        <nav className="border-b border-[var(--border)] bg-[var(--surface)]">
          <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
            <a href="/" className="text-xl font-bold text-[var(--accent)]">
              ✨ AutoNovel
            </a>
            <div className="flex gap-4">
              <a href="/" className="text-[var(--text-dim)] hover:text-[var(--text)] transition">
                仪表盘
              </a>
              <a href="/novel/new" className="text-[var(--text-dim)] hover:text-[var(--text)] transition">
                新建小说
              </a>
              <a href="/settings" className="text-[var(--text-dim)] hover:text-[var(--text)] transition">
                Agent 配置
              </a>
            </div>
          </div>
        </nav>
        <main className="max-w-7xl mx-auto px-6 py-8">{children}</main>
      </body>
    </html>
  );
}
