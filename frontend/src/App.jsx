import { useState } from "react";
import "./App.css";
import Shelf from "./Shelf";
import StoryJourney from "./pages/StoryJourney";
import InteractiveStory from "./pages/InteractiveStory";
import Poem from "./pages/Poem";
import Song from "./pages/Song";
import Folktale from "./pages/Folktale";

const STARS = [
  { top: "8%", left: "12%", size: 5, delay: "0s" },
  { top: "22%", left: "34%", size: 3, delay: "0.7s" },
  { top: "4%", left: "58%", size: 4, delay: "1.4s" },
  { top: "30%", left: "80%", size: 3, delay: "0.4s" },
  { top: "14%", left: "92%", size: 5, delay: "2s" },
];

export default function App() {
  const [profile, setProfile] = useState({ name: "Alex", age: 6, interests: "animals, space" });
  const [tone, setTone] = useState("adventure");
  const [language, setLanguage] = useState("English");
  const [mode, setMode] = useState("story");

  return (
    <div className="shell">
      <div className="hero">
        <div className="hero__stars" aria-hidden="true">
          {STARS.map((s, i) => (
            <span key={i} className="hero__star" style={{ top: s.top, left: s.left, width: s.size, height: s.size, animationDelay: s.delay }} />
          ))}
        </div>
        <div className="hero__eyebrow">a bedtime creative companion</div>
        <h1>TinyTales</h1>
        <p>
          Stories, poems, songs and folktales spun from a single idea — in your child's
          language, at their reading level, read aloud when it's time to wind down.
          Runs fully on your own machine, no cloud API involved.
        </p>
      </div>

      <div className="layout">
        <Shelf
          profile={profile} setProfile={setProfile}
          tone={tone} setTone={setTone}
          language={language} setLanguage={setLanguage}
          mode={mode} setMode={setMode}
          showLanguage={mode === "story"}
        />

        <main className="page">
          {mode === "story" && <StoryJourney profile={profile} tone={tone} language={language} />}
          {mode === "interactive" && <InteractiveStory profile={profile} tone={tone} />}
          {mode === "poem" && <Poem profile={profile} tone={tone} />}
          {mode === "song" && <Song profile={profile} />}
          {mode === "folktale" && <Folktale tone={tone} />}
        </main>
      </div>

      <footer>TinyTales — an academic NLP prototype, running entirely on local, self-hosted models.</footer>
    </div>
  );
}
