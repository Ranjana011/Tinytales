import { useState } from "react";
import { api } from "../api";

export default function InteractiveStory({ profile, tone }) {
  const [topic, setTopic] = useState("a brave elephant");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [history, setHistory] = useState([]);
  const [beat, setBeat] = useState(null);

  async function handleStart() {
    setLoading(true);
    setError(null);
    setBeat(null);
    setHistory([]);
    try {
      const data = await api.startInteractive({
        topic, tone,
        profile: { name: profile.name, age: profile.age, interests: profile.interests.split(",").map((s) => s.trim()).filter(Boolean) },
      });
      setSessionId(data.session_id);
      setHistory(data.history);
      setBeat(data.beat);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleChoice(choice) {
    setLoading(true);
    setError(null);
    try {
      const data = await api.chooseInteractive({ session_id: sessionId, choice });
      setHistory(data.history);
      setBeat(data.beat);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h2>Interactive Story</h2>
      <p className="page__intro">The story pauses at each turn and lets the child choose what happens next.</p>

      <div className="field">
        <label htmlFor="itopic">Story topic</label>
        <input id="itopic" type="text" value={topic} onChange={(e) => setTopic(e.target.value)} />
      </div>

      <button className="btn-primary" onClick={handleStart} disabled={loading || !topic.trim()}>
        {loading && !beat ? "Starting..." : "▶️ Start story"}
      </button>

      {error && <div className="error-banner" style={{ marginTop: "1.5rem" }}>{error}</div>}

      {beat && (
        <div className="result">
          <div className="beat-history">
            {history.slice(1).map((line, i) => (<p key={i}>{line}</p>))}
          </div>

          {beat.is_ending || !beat.options?.length ? (
            <p className="ending-banner">The End. 🎉</p>
          ) : (
            <div className="choices">
              {beat.options.map((opt) => (
                <button key={opt} className="choice-btn" disabled={loading} onClick={() => handleChoice(opt)}>
                  {opt}
                </button>
              ))}
            </div>
          )}

          {loading && beat && (
            <div className="spinner-row"><span className="spinner" /> Continuing the story...</div>
          )}
        </div>
      )}
    </div>
  );
}
