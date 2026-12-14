const API_BASE = "http://localhost:8000";

async function post(path, body) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const errJson = await res.json();
      detail = errJson.detail || detail;
    } catch {
      /* ignore parse failure, use statusText */
    }
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  health: () => fetch(`${API_BASE}/api/health`).then((r) => r.json()),
  createStory: (payload) => post("/api/story", payload),
  startInteractive: (payload) => post("/api/interactive/start", payload),
  chooseInteractive: (payload) => post("/api/interactive/choose", payload),
  createPoem: (payload) => post("/api/poem", payload),
  createSong: (payload) => post("/api/song", payload),
  createFolktale: (payload) => post("/api/folktale", payload),
  translateWord: (payload) => post("/api/translate-word", payload),
  audioUrl: (path) => `${API_BASE}${path}`,
};