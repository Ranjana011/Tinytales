import { useState, useRef, useEffect } from "react";
import { api } from "./api";

const LANGUAGES = ["English", "Tamil", "Hindi", "Spanish", "French"];

const CSS = `
.ct-word { cursor: pointer; border-radius: 4px; }
.ct-word:hover { background: rgba(244, 185, 66, 0.3); }
`;

/**
 * Select a word (click, double-click or drag) or a phrase to see its meaning
 * in another language. Uses the local NLLB model via /api/translate-word.
 */
export default function ClickableText({ text }) {
  const [popover, setPopover] = useState(null); // { word, top, left }
  const [language, setLanguage] = useState("Tamil");
  const [translation, setTranslation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const requestId = useRef(0);
  const languageRef = useRef(language);
  languageRef.current = language;

  useEffect(() => {
    if (!popover) return;
    const close = () => setPopover(null);
    window.addEventListener("scroll", close, true);
    return () => window.removeEventListener("scroll", close, true);
  }, [popover]);

  async function lookUp(word, lang) {
    const id = ++requestId.current;
    setLoading(true);
    setError(null);
    setTranslation(null);
    try {
      const data = await api.translateWord({ word, target_language: lang });
      if (id === requestId.current) setTranslation(data.translation);
    } catch (e) {
      if (id === requestId.current) setError(e.message);
    } finally {
      if (id === requestId.current) setLoading(false);
    }
  }

  function openFor(word, rect) {
    const left = Math.max(8, Math.min(rect.left, window.innerWidth - 270));
    setPopover({ word, top: rect.bottom + 6, left });
    lookUp(word, languageRef.current);
  }

  // One handler for every way of picking text: single click, double-click,
  // or dragging across a word or phrase.
  function handleMouseUp(e) {
    const sel = window.getSelection();
    const selected = sel ? sel.toString().trim() : "";

    if (selected && selected.length <= 80 && sel.rangeCount > 0) {
      const word = selected.replace(/^[^\p{L}]+|[^\p{L}]+$/gu, "");
      if (word) openFor(word, sel.getRangeAt(0).getBoundingClientRect());
      return;
    }

    const el = e.target.closest ? e.target.closest(".ct-word") : null;
    if (el) {
      const word = el.textContent.replace(/[^\p{L}'-]/gu, "");
      if (word) openFor(word, el.getBoundingClientRect());
    }
  }

  function changeLanguage(lang) {
    setLanguage(lang);
    if (popover) lookUp(popover.word, lang);
  }

  const parts = text.split(/(\s+)/);

  return (
    <div onMouseUp={handleMouseUp}>
      <style>{CSS}</style>
      <p className="story-text">
        {parts.map((w, i) =>
          /^\s+$/.test(w) ? (
            w
          ) : (
            <span key={i} className="ct-word">{w}</span>
          )
        )}
      </p>

      {popover && (
        <div
          onMouseUp={(e) => e.stopPropagation()}
          style={{
            position: "fixed", top: popover.top, left: popover.left, zIndex: 1000,
            width: 250, background: "#2a3d68", color: "#f5efe0",
            border: "1px solid rgba(244,239,224,0.25)", borderRadius: 12,
            padding: "0.8rem 0.9rem", boxShadow: "0 12px 30px rgba(6,10,24,0.6)",
            fontSize: "0.92rem",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
            <strong style={{ color: "#f9d488" }}>{popover.word}</strong>
            <button
              onClick={() => setPopover(null)}
              aria-label="Close"
              style={{ background: "none", border: "none", color: "#f5efe0", fontSize: "1.1rem", cursor: "pointer" }}
            >
              ×
            </button>
          </div>
          <select
            value={language}
            onChange={(e) => changeLanguage(e.target.value)}
            style={{ width: "100%", padding: "0.4rem", marginBottom: 8, borderRadius: 8 }}
          >
            {LANGUAGES.map((l) => (<option key={l} value={l}>{l}</option>))}
          </select>
          {loading && <div style={{ fontStyle: "italic", opacity: 0.7 }}>Translating...</div>}
          {error && <div style={{ color: "#f7a394" }}>{error}</div>}
          {translation && !loading && (
            <div style={{ color: "#7fd0a3", fontWeight: 700, fontSize: "1.1rem" }}>{translation}</div>
          )}
        </div>
      )}
    </div>
  );
}