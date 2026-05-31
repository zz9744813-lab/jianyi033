"use client";
import { useEffect, useState } from "react";

const AGENT_NAMES: Record<string, string> = {
  director: "🎬 总导演",
  worldbuilder: "🌍 世界观",
  character: "👥 角色",
  plot: "📖 剧情",
  writer: "✍️ 写手",
  editor: "📝 编辑",
  summarizer: "📌 摘要",
};

interface AgentConfig {
  name: string;
  api_base: string;
  model: string;
  temperature: number;
  has_api_key: boolean;
}

export default function Settings() {
  const [configs, setConfigs] = useState<AgentConfig[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/pipeline/agents/config`)
      .then((r) => r.json())
      .then(setConfigs)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-3xl font-bold mb-2">⚙️ Agent 配置</h1>
      <p className="text-[var(--text-dim)] mb-8">每个 Agent 可以配置不同的 API 和模型，充分利用你的多 API 资源</p>

      {loading ? (
        <div className="text-center py-12 text-[var(--text-dim)]">加载中...</div>
      ) : (
        <div className="space-y-4">
          {configs.map((cfg) => (
            <div key={cfg.name} className="card">
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-bold text-lg">{AGENT_NAMES[cfg.name] || cfg.name}</h3>
                <span className={`text-xs px-2 py-1 rounded ${cfg.has_api_key ? "bg-[var(--success)]/20 text-[var(--success)]" : "bg-[var(--warning)]/20 text-[var(--warning)]"}`}>
                  {cfg.has_api_key ? "已配置" : "使用默认"}
                </span>
              </div>
              <div className="grid grid-cols-3 gap-4 text-sm">
                <div>
                  <span className="text-[var(--text-dim)]">模型</span>
                  <p className="font-mono mt-1">{cfg.model}</p>
                </div>
                <div>
                  <span className="text-[var(--text-dim)]">API</span>
                  <p className="font-mono mt-1 truncate">{cfg.api_base}</p>
                </div>
                <div>
                  <span className="text-[var(--text-dim)]">温度</span>
                  <p className="font-mono mt-1">{cfg.temperature}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="card mt-8">
        <h3 className="font-bold mb-3">💡 如何配置？</h3>
        <div className="text-sm text-[var(--text-dim)] space-y-2">
          <p>通过环境变量配置各 Agent 的 API，格式：</p>
          <pre className="bg-dark-950 rounded p-3 font-mono text-xs">
{`# 默认 API（所有 Agent 的兜底）
DEFAULT_API_BASE=https://api.openai.com/v1
DEFAULT_API_KEY=sk-xxx
DEFAULT_MODEL=gpt-4o

# 单独配置某个 Agent
WRITER_API_BASE=https://api.anthropic.com/v1
WRITER_API_KEY=sk-ant-xxx
WRITER_MODEL=claude-sonnet-4-20250514

DIRECTOR_API_BASE=https://integrate.api.nvidia.com/v1
DIRECTOR_API_KEY=nvapi-xxx
DIRECTOR_MODEL=deepseek-ai/deepseek-r1`}
          </pre>
        </div>
      </div>
    </div>
  );
}
