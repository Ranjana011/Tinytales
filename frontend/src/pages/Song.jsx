import { useState } from "react";
import { api } from "../api";
import ClickableText from "../ClickableText";

const STYLES = ["lullaby", "playful sing-along", "counting song"];
const LANGUAGES = ["English", "Tamil", "Hindi", "Spanish", "French"];

export default function Song({ profile }) {
  const [topic, setTopic] = useState("counting stars");
  const [style, setStyle] = useState("lullaby");
  const [sing, setSing] = useState(true);
  const [singLanguage, setSingLanguage] = useState("English");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [song, setSong] = useState(null);
  const [audioUrl, setAudioUrl] = useState(null);

  async function handleCreate() {
    setLoading(true);
    setError(null);
    setSong(null);
    setAudioUrl(null);
    try {
      const data = await api.createSong({
        topic, style, sing, language: singLanguage,
        profile: { name: profile.name, age: profile.age, interests: profile.interests.split(",").map((s) => s.trim()).filter(Boolean) },
      });
      setSong(data.song);
      if (data.audio_url) setAudioUrl(data.audio_url);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h2>Song</h2>
      <p className="page__intro">
        A simple, singable song with a verse and chorus. Click any word in the result to see
        what it means in another language.
      </p>

      <div className="field">
        <label htmlFor="stopic">Song topic</label>
        <input id="stopic" type="text" value={topic} onChange={(e) => setTopic(e.target.value)} />
      </div>

      <div className="field" style={{ maxWidth: "16rem" }}>
        <label htmlFor="style">Style</label>
        <select id="style" value={style} onChange={(e) => setStyle(e.target.value)}>
          {STYLES.map((s) => (<option key={s} value={s}>{s}</option>))}
        </select>
      </div>

      <div className="checkbox-row">
        <input id="ssing" type="checkbox" checked={sing} onChange={(e) => setSing(e.target.checked)} />
        <label htmlFor="ssing">Sing it (spoken lyrics over a gentle background melody)</label>
      </div>
      {sing && (
        <div className="field" style={{ maxWidth: "14rem" }}>
          <label htmlFor="ssinglang">Sing in</label>
          <select id="ssinglang" value={singLanguage} onChange={(e) => setSingLanguage(e.target.value)}>
            {LANGUAGES.map((l) => (<option key={l} value={l}>{l}</option>))}
          </select>
        </div>
      )}

      <button className="btn-primary" onClick={handleCreate} disabled={loading || !topic.trim()}>
        {loading ? "Writing..." : "🎵 Write song"}
      </button>

      {error && <div className="error-banner" style={{ marginTop: "1.5rem" }}>{error}</div>}

      {song && (
        <div className="result story-block">
          <ClickableText text={song} />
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