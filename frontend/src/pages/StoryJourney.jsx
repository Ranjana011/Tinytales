import { useState } from "react";
import { api } from "../api";
import ClickableText from "../ClickableText";
import CharacterDoll from "../CharacterDoll";

function QuizItem({ q, index }) {
  const [selected, setSelected] = useState(null);
  const [checked, setChecked] = useState(false);

  return (
    <div className="quiz-item">
      <div className="quiz-item__question">{index + 1}. {q.question}</div>
      <div className="quiz-options">
        {q.options.map((opt) => (
          <label className="quiz-option" key={opt}>
            <input type="radio" name={`q-${index}`} checked={selected === opt}
              onChange={() => { setSelected(opt); setChecked(false); }} />
            {opt}
          </label>
        ))}
      </div>
      <button className="btn-secondary" disabled={!selected} onClick={() => setChecked(true)}>
        Check answer
      </button>
      {checked && (
        <p className={`quiz-feedback ${selected === q.correct_answer ? "correct" : "incorrect"}`} style={{ marginTop: "0.6rem" }}>
          {selected === q.correct_answer ? "Correct! 🎉" : `Not quite — the answer is: ${q.correct_answer}`}
        </p>
      )}
    </div>
  );
}

export default function StoryJourney({ profile, tone, language }) {
  const [topic, setTopic] = useState("a brave elephant");
  const [numQuestions, setNumQuestions] = useState(5);
  const [subject, setSubject] = useState("science");
  const [narrate, setNarrate] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  async function handleCreate() {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const data = await api.createStory({
        topic, tone, language,
        profile: { name: profile.name, age: profile.age, interests: profile.interests.split(",").map((s) => s.trim()).filter(Boolean) },
        num_quiz_questions: numQuestions,
        educational_subject: subject,
        narrate,
      });
      setResult({ ...data, usedTone: tone });
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h2>Full Story Journey</h2>
      <p className="page__intro">
        One topic flows through the whole pipeline: a character is created (its name comes from
        our own trained model), a story is written and translated, a moral is drawn out, a quiz
        is built, and, if you like, the story is read aloud. Click or select any word to see its
        meaning in another language.
      </p>

      <div className="field">
        <label htmlFor="topic">Story topic</label>
        <input id="topic" type="text" value={topic} onChange={(e) => setTopic(e.target.value)} />
      </div>

      <div style={{ display: "flex", gap: "1rem", flexWrap: "wrap" }}>
        <div className="field" style={{ minWidth: "10rem" }}>
          <label htmlFor="numq">Quiz questions</label>
          <input id="numq" type="number" min="1" max="10" value={numQuestions} onChange={(e) => setNumQuestions(Number(e.target.value))} />
        </div>
        <div className="field" style={{ minWidth: "10rem" }}>
          <label htmlFor="subject">Educational subject</label>
          <input id="subject" type="text" value={subject} onChange={(e) => setSubject(e.target.value)} />
        </div>
      </div>

      <div className="checkbox-row">
        <input id="narrate" type="checkbox" checked={narrate} onChange={(e) => setNarrate(e.target.checked)} />
        <label htmlFor="narrate">Generate audio narration</label>
      </div>

      <button className="btn-primary" onClick={handleCreate} disabled={loading || !topic.trim()}>
        {loading ? "Creating..." : "✨ Create story"}
      </button>

      {loading && (
        <div className="spinner-row">
          <span className="spinner" /> Character → story → translation → quiz... (local models can take a moment)
        </div>
      )}

      {error && <div className="error-banner" style={{ marginTop: "1.5rem" }}>{error}</div>}

      {result && (
        <div className="result">
          <div className="character-strip" style={{ display: "flex", alignItems: "center", gap: "1.2rem" }}>
            <CharacterDoll character={result.character} topic={result.topic} tone={result.usedTone} size={110} />
            <div>
              <div className="character-strip__name">{result.character?.name}</div>
              <div className="character-strip__desc">
                {result.character?.description} {result.character?.personality ? `(${result.character.personality})` : ""}
              </div>
            </div>
          </div>

          <div className="story-block">
            <h3>Story ({result.language})</h3>
            <ClickableText text={result.story} />
          </div>

          {result.story_english && (
            <details>
              <summary>View English draft</summary>
              <ClickableText text={result.story_english} />
            </details>
          )}

          <p className="moral-quote">"{result.moral}"</p>

          <div className="edu-note">
            <strong style={{ color: "var(--color-text)" }}>Did you know?</strong> {result.educational_note}
          </div>

          {result.quiz?.length > 0 && (
            <div className="story-block" style={{ marginTop: "1.8rem" }}>
              <h3>Story quiz</h3>
              {result.quiz.map((q, i) => (<QuizItem q={q} index={i} key={i} />))}
            </div>
          )}

          {result.audio_url && (
            <audio controls src={api.audioUrl(result.audio_url)}>
              Your browser doesn't support audio playback.
            </audio>
          )}
        </div>
      )}
    </div>
  );
}