const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface Novel {
  id: number;
  title: string;
  genre: string;
  style: string;
  language: string;
  synopsis: string;
  world_setting: string;
  outline: string;
  target_chapters: number;
  status: string;
  current_chapter: number;
  chapter_count: number;
  created_at: string;
  updated_at: string;
}

export interface Chapter {
  id: number;
  novel_id: number;
  number: number;
  title: string;
  outline: string;
  content: string;
  summary: string;
  word_count: number;
  status: string;
  editor_feedback: string;
  revision_count: number;
  created_at: string;
  updated_at: string;
}

export interface Character {
  id: number;
  novel_id: number;
  name: string;
  role: string;
  description: string;
  personality: string;
  background: string;
  relationships: string;
  arc: string;
}

export interface AgentLog {
  id: number;
  novel_id: number;
  chapter_id: number | null;
  agent_name: string;
  action: string;
  input_tokens: number;
  output_tokens: number;
  duration_seconds: number;
  model_used: string;
  status: string;
  error_message: string;
  created_at: string;
}

export interface PipelineProgress {
  novel_id: number;
  status: string;
  current_chapter: number;
  target_chapters: number;
  step: string;
  detail: string;
  progress: number;
}

async function apiFetch(path: string, options?: RequestInit) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'API Error');
  }
  return res.json();
}

export const api = {
  // Novels
  listNovels: () => apiFetch('/api/novels') as Promise<{ novels: Novel[]; total: number }>,
  getNovel: (id: number) => apiFetch(`/api/novels/${id}`) as Promise<Novel>,
  createNovel: (data: Partial<Novel>) =>
    apiFetch('/api/novels', { method: 'POST', body: JSON.stringify(data) }) as Promise<Novel>,
  deleteNovel: (id: number) => apiFetch(`/api/novels/${id}`, { method: 'DELETE' }),

  // Chapters
  listChapters: (novelId: number) => apiFetch(`/api/novels/${novelId}/chapters`) as Promise<Chapter[]>,
  getChapter: (novelId: number, num: number) =>
    apiFetch(`/api/novels/${novelId}/chapters/${num}`) as Promise<Chapter>,
  editChapter: (novelId: number, num: number, data: Partial<Chapter>) =>
    apiFetch(`/api/novels/${novelId}/chapters/${num}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }) as Promise<Chapter>,

  // Characters
  listCharacters: (novelId: number) =>
    apiFetch(`/api/novels/${novelId}/characters`) as Promise<Character[]>,

  // Logs
  listLogs: (novelId: number) =>
    apiFetch(`/api/novels/${novelId}/logs`) as Promise<AgentLog[]>,

  // Pipeline
  startPlanning: (novelId: number) =>
    apiFetch(`/api/pipeline/plan/${novelId}`, { method: 'POST' }),
  startGeneration: (novelId: number) =>
    apiFetch(`/api/pipeline/generate/${novelId}`, { method: 'POST' }),
  generateChapter: (novelId: number, chapterNum: number) =>
    apiFetch(`/api/pipeline/generate-chapter/${novelId}/${chapterNum}`, { method: 'POST' }),
  getProgress: (novelId: number) =>
    apiFetch(`/api/pipeline/progress/${novelId}`) as Promise<PipelineProgress>,
};
