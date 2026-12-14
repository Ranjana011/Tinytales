const TONES = ["funny", "happy", "adventure", "bedtime", "curious", "brave"];
const LANGUAGES = ["English", "Tamil", "Hindi", "Spanish", "French"];
const MODES = [
  { id: "story", label: "Full Story Journey" },
  { id: "interactive", label: "Interactive Story" },
  { id: "poem", label: "Poem" },
  { id: "song", label: "Song" },
  { id: "folktale", label: "Folktale" },
];

export default function Shelf({ profile, setProfile, tone, setTone, language, setLanguage, mode, setMode, showLanguage }) {
  return (
    <aside className="shelf">
      <div className="shelf__section">
        <span className="shelf__label">Child profile</span>
        <div className="field">
          <label htmlFor="name">Name</label>
          <input id="name" type="text" value={profile.name} onChange={(e) => setProfile({ ...profile, name: e.target.value })} />
        </div>
        <div className="field">
          <label htmlFor="age">Age — <span className="range-value">{profile.age}</span></label>
          <input id="age" type="range" min="2" max="12" value={profile.age} onChange={(e) => setProfile({ ...profile, age: Number(e.target.value) })} />
        </div>
        <div className="field">
          <label htmlFor="interests">Interests</label>
          <input id="interests" type="text" placeholder="animals, space" value={profile.interests} onChange={(e) => setProfile({ ...profile, interests: e.target.value })} />
        </div>
      </div>

      <div className="shelf__section">
        <span className="shelf__label">Tone</span>
        <div className="field">
          <select value={tone} onChange={(e) => setTone(e.target.value)}>
            {TONES.map((t) => (<option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>))}
          </select>
        </div>
        {showLanguage && (
          <div className="field">
            <label htmlFor="language">Language</label>
            <select id="language" value={language} onChange={(e) => setLanguage(e.target.value)}>
              {LANGUAGES.map((l) => (<option key={l} value={l}>{l}</option>))}
            </select>
          </div>
        )}
      </div>

      <div className="shelf__section">
        <span className="shelf__label">Create</span>
        <nav className="bookmarks">
          {MODES.map((m) => (
            <button key={m.id} className={`bookmark ${mode === m.id ? "active" : ""}`} onClick={() => setMode(m.id)}>
              {m.label}
            </button>
          ))}
        </nav>
      </div>
    </aside>
  );
}
