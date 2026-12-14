import { useState } from "react";
import { api } from "../api";

export default function Folktale({ tone }) {
  const [theme, setTheme] = useState("a clever tortoise in an African village");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [tale, setTale] = useState(null);

  async function handleCreate() {
    setLoading(true);
    setError(null);
    setTale(null);
    try {
      const data = await api.createFolktale({ theme, tone });
      setTale(data.folktale);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h2>Folktale</h2>
      <p className="page__intro">An original tale in the style of a traditional folktale, inspired by a culture or theme.</p>

      <div className="field">
        <label htmlFor="theme">Cultural theme or region</label>
        <input id="theme" type="text" value={theme} onChange={(e) => setTheme(e.target.value)} />
      </div>

      <button className="btn-primary" onClick={handleCreate} disabled={loading || !theme.trim()}>
        {loading ? "Weaving..." : "📜 Generate folktale"}
      </button>

      {error && <div className="error-banner" style={{ marginTop: "1.5rem" }}>{error}</div>}

      {tale && (
        <div className="result story-block">
          <p className="story-text">{tale}</p>
        </div>
      )}
    </div>
  );
}
