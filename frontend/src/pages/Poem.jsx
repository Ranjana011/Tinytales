import { useState } from "react";
import { api } from "../api";
import ClickableText from "../ClickableText";

const LANGUAGES = ["English", "Tamil", "Hindi", "Spanish", "French"];

export default function Poem({ profile, tone }) {
  const [topic, setTopic] = useState("the rainbow after the rain");
  const [sing, setSing] = useState(false);
  const [singLanguage, setSingLanguage] = useState("English");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [poem, setPoem] = useState(null);
  const [audioUrl, setAudioUrl] = useState(null);

  async function handleCreate() {
    setLoading(true);
    setError(null);
    setPoem(null);
    setAudioUrl(null);
    try {
      const data = await api.createPoem({
        topic, tone, sing, language: singLanguage,
        profile: { name: profile.name, age: profile.age, interests: profile.interests.split(",").map((s) => s.trim()).filter(Boolean) },
      });
      setPoem(data.poem);
      if (data.audio_url) setAudioUrl(data.audio_url);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h2>Poem</h2>
      <p className="page__intro">
        A short, rhyming poem built around a topic your child loves. Click any word in the
        result to see what it means in another language.
      </p>

      <div className="field">
        <label htmlFor="ptopic">Poem topic</label>
        <input id="ptopic" type="text" value={topic} onChange={(e) => setTopic(e.target.value)} />
      </div>

      <div className="checkbox-row">
        <input id="psing" type="checkbox" checked={sing} onChange={(e) => setSing(e.target.checked)} />
        <label htmlFor="psing">Sing it (spoken lyrics over a gentle background melody)</label>
      </div>
      {sing && (
        <div className="field" style={{ maxWidth: "14rem" }}>
          <label htmlFor="psinglang">Sing in</label>
          <select id="psinglang" value={singLanguage} onChange={(e) => setSingLanguage(e.target.value)}>
            {LANGUAGES.map((l) => (<option key={l} value={l}>{l}</option>))}
          </select>
        </div>
      )}

      <button className="btn-primary" onClick={handleCreate} disabled={loading || !topic.trim()}>
        {loading ? "Writing..." : "✨ Write poem"}
      </button>

      {error && <div className="error-banner" style={{ marginTop: "1.5rem" }}>{error}</div>}

      {poem && (
        <div className="result story-block">
          <ClickableText text={poem} />
          {audioUrl && (
            <audio controls src={api.audioUrl(audioUrl)}>
              Your browser doesn't support audio playback.
            </audio>
          )}
        </div>
      )}
    </div>
  );
}