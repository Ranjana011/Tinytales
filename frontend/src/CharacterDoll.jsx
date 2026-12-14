const PALETTE = {
  elephant: { body: "#9fb3c8", belly: "#d6e0ea", inner: "#f2b8c6", dark: "#7f98b2" },
  fox: { body: "#f08a3c", belly: "#fff3e0", inner: "#4a3030", dark: "#d9702a" },
  rabbit: { body: "#f1e8de", belly: "#ffffff", inner: "#f6b3c0", dark: "#d9c8b8" },
  bear: { body: "#a9714b", belly: "#e8c9a5", inner: "#6e452b", dark: "#8a5736" },
  cat: { body: "#b9bfc9", belly: "#eef0f3", inner: "#f4b5c3", dark: "#8f97a5" },
  dog: { body: "#d9a86c", belly: "#f6e3c6", inner: "#8a5a2b", dark: "#b8864a" },
  lion: { body: "#f2b84b", belly: "#fbe6b0", inner: "#c97b2a", dark: "#d99a2b" },
  owl: { body: "#8f6b4f", belly: "#e3cfb4", inner: "#5b4130", dark: "#6f4f38" },
  robot: { body: "#aab7c6", belly: "#dfe6ee", inner: "#4cc3d9", dark: "#7f8da0" },
  dragon: { body: "#6cc08b", belly: "#e4f4a8", inner: "#f2a65a", dark: "#4fa774" },
  unicorn: { body: "#f6f0ff", belly: "#ffffff", inner: "#c9a7ff", dark: "#d8c6f5" },
  kid: { body: "#f1c9a5", belly: "#f1c9a5", inner: "#5a3a2a", dark: "#d9a982" },
};

const KEYWORDS = [
  ["elephant", /\belephants?\b/],
  ["rabbit", /\b(rabbit|bunny|bunnies|hare)s?\b/],
  ["fox", /\bfox(es)?\b/],
  ["bear", /\b(bear|panda|teddy)s?\b/],
  ["cat", /\b(cat|kitten|kitty|tiger)s?\b/],
  ["dog", /\b(dog|puppy|pup|wolf)s?\b/],
  ["lion", /\blions?\b/],
  ["owl", /\bowls?\b/],
  ["robot", /\b(robot|droid|android)s?\b/],
  ["dragon", /\bdragons?\b/],
  ["unicorn", /\b(unicorn|pony|horse)s?\b/],
];

const ACCENTS = ["#f2765f", "#7fd0a3", "#f4b942", "#8fb4ff", "#d49bff"];
const HAIR = ["#3b2a20", "#6b4226", "#c98b3a", "#222233", "#8a3b2a"];
const SKIN = ["#f1c9a5", "#e0a97c", "#c68a5e", "#8d5a3b", "#f6dcc4"];
const TONE_ACCESSORY = {
  adventure: "explorer", bedtime: "nightcap", funny: "party",
  brave: "cape", happy: "bow", curious: "glasses",
};
const HATS = ["explorer", "nightcap", "party"];
const NO_HAT = ["rabbit", "unicorn", "dragon", "robot"];

function hash(str) {
  let h = 0;
  for (let i = 0; i < str.length; i++) h = (h * 31 + str.charCodeAt(i)) >>> 0;
  return h;
}

export function detectSpecies(topic, description) {
  for (const source of [topic, description]) {
    const t = (source || "").toLowerCase();
    for (const [name, re] of KEYWORDS) if (re.test(t)) return name;
  }
  return "kid";
}

const CSS = `
@keyframes tt-doll-bob { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-3px); } }
@keyframes tt-doll-blink { 0%,94%,100% { transform: scaleY(1); } 97% { transform: scaleY(0.1); } }
.tt-doll-bob { animation: tt-doll-bob 3s ease-in-out infinite; }
.tt-doll-eyes { animation: tt-doll-blink 4.5s infinite; transform-box: fill-box; transform-origin: center; }
@media (prefers-reduced-motion: reduce) { .tt-doll-bob, .tt-doll-eyes { animation: none; } }
`;

const INK = "#2b2233";

function Behind({ species, p, accent }) {
  switch (species) {
    case "elephant":
      return (
        <g>
          <circle cx="26" cy="60" r="18" fill={p.body} />
          <circle cx="26" cy="60" r="11" fill={p.inner} opacity="0.85" />
          <circle cx="94" cy="60" r="18" fill={p.body} />
          <circle cx="94" cy="60" r="11" fill={p.inner} opacity="0.85" />
        </g>
      );
    case "lion":
      return (
        <g fill={p.inner}>
          <circle cx="60" cy="60" r="43" />
          {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => (
            <circle key={a} cx={60 + 42 * Math.cos((a * Math.PI) / 180)} cy={60 + 42 * Math.sin((a * Math.PI) / 180)} r="9" />
          ))}
        </g>
      );
    case "dog":
      return (
        <g fill={p.inner}>
          <ellipse cx="29" cy="54" rx="10" ry="20" transform="rotate(14 29 54)" />
          <ellipse cx="91" cy="54" rx="10" ry="20" transform="rotate(-14 91 54)" />
        </g>
      );
    case "rabbit":
      return (
        <g>
          <ellipse cx="46" cy="22" rx="9" ry="23" fill={p.body} transform="rotate(-6 46 22)" />
          <ellipse cx="46" cy="24" rx="4.5" ry="16" fill={p.inner} transform="rotate(-6 46 24)" />
          <ellipse cx="74" cy="22" rx="9" ry="23" fill={p.body} transform="rotate(6 74 22)" />
          <ellipse cx="74" cy="24" rx="4.5" ry="16" fill={p.inner} transform="rotate(6 74 24)" />
        </g>
      );
    case "bear":
      return (
        <g>
          <circle cx="33" cy="33" r="12" fill={p.body} />
          <circle cx="33" cy="33" r="6.5" fill={p.inner} />
          <circle cx="87" cy="33" r="12" fill={p.body} />
          <circle cx="87" cy="33" r="6.5" fill={p.inner} />
        </g>
      );
    case "fox":
      return (
        <g>
          <polygon points="33,44 38,9 60,30" fill={p.body} />
          <polygon points="39,38 41,20 52,31" fill={p.inner} />
          <polygon points="87,44 82,9 60,30" fill={p.body} />
          <polygon points="81,38 79,20 68,31" fill={p.inner} />
        </g>
      );
    case "cat":
      return (
        <g>
          <polygon points="31,46 35,13 58,31" fill={p.body} />
          <polygon points="37,40 38,22 50,32" fill={p.inner} />
          <polygon points="89,46 85,13 62,31" fill={p.body} />
          <polygon points="83,40 82,22 70,32" fill={p.inner} />
        </g>
      );
    case "owl":
      return (
        <g>
          <polygon points="33,42 36,12 56,30" fill={p.dark} />
          <polygon points="87,42 84,12 64,30" fill={p.dark} />
        </g>
      );
    case "dragon":
      return (
        <g>
          <polygon points="40,34 45,10 56,30" fill={p.inner} />
          <polygon points="80,34 75,10 64,30" fill={p.inner} />
        </g>
      );
    case "unicorn":
      return (
        <g>
          <polygon points="40,36 42,18 53,30" fill={p.body} />
          <polygon points="80,36 78,18 67,30" fill={p.body} />
          <circle cx="30" cy="48" r="11" fill={accent} />
          <circle cx="27" cy="63" r="10" fill={accent} opacity="0.85" />
          <circle cx="31" cy="77" r="8" fill={accent} opacity="0.7" />
        </g>
      );
    default:
      return null;
  }
}

function Face({ species, p }) {
  const muzzle = (cy) => <ellipse cx="60" cy={cy} rx="15" ry="11" fill={p.belly} />;
  switch (species) {
    case "elephant":
      return (
        <g fill="none" strokeLinecap="round">
          <path d="M60 62 C60 82, 58 94, 44 96" stroke={p.dark} strokeWidth="17" />
          <path d="M60 62 C60 82, 58 94, 44 96" stroke={p.body} strokeWidth="13" />
          <path d="M55 74 L65 74 M55 82 L65 82" stroke={p.dark} strokeWidth="1.6" opacity="0.7" />
        </g>
      );
    case "fox":
      return (
        <g>
          {muzzle(70)}
          <circle cx="60" cy="64" r="3.6" fill={INK} />
        </g>
      );
    case "rabbit":
      return (
        <g>
          <circle cx="60" cy="65" r="3" fill="#f08fa5" />
          <rect x="56.5" y="75" width="3.2" height="5.5" rx="1" fill="#fff" stroke="#e5d6c8" strokeWidth="0.6" />
          <rect x="60.3" y="75" width="3.2" height="5.5" rx="1" fill="#fff" stroke="#e5d6c8" strokeWidth="0.6" />
        </g>
      );
    case "bear":
      return (
        <g>
          {muzzle(68)}
          <ellipse cx="60" cy="63" rx="5" ry="3.5" fill={INK} />
        </g>
      );
    case "cat":
      return (
        <g>
          <path d="M54 36 L55 44 M60 34 L60 43 M66 36 L65 44" stroke={p.dark} strokeWidth="2" strokeLinecap="round" />
          <polygon points="57,63 63,63 60,67" fill="#f08fa5" />
          <path d="M42 66 L22 62 M42 71 L22 73 M78 66 L98 62 M78 71 L98 73" stroke={INK} strokeWidth="1.3" strokeLinecap="round" opacity="0.6" />
        </g>
      );
    case "dog":
      return (
        <g>
          <ellipse cx="72" cy="53" rx="10" ry="9" fill={p.inner} opacity="0.55" />
          {muzzle(70)}
          <ellipse cx="60" cy="64" rx="5" ry="3.5" fill={INK} />
        </g>
      );
    case "lion":
      return (
        <g>
          <circle cx="37" cy="36" r="8" fill={p.body} />
          <circle cx="83" cy="36" r="8" fill={p.body} />
          {muzzle(70)}
          <polygon points="55,62 65,62 60,68" fill={INK} />
        </g>
      );
    case "dragon":
      return (
        <g>
          <ellipse cx="60" cy="70" rx="15" ry="10" fill={p.belly} />
          <circle cx="54" cy="68" r="1.6" fill={p.dark} />
          <circle cx="66" cy="68" r="1.6" fill={p.dark} />
        </g>
      );
    case "unicorn":
      return (
        <g>
          <polygon points="55,32 60,0 65,32" fill="#f4b942" />
          <path d="M56 24 L64 20 M57 16 L63 12" stroke="#d98a1f" strokeWidth="1.4" strokeLinecap="round" />
          <ellipse cx="60" cy="71" rx="14" ry="10" fill={p.belly} />
          <circle cx="55" cy="70" r="1.5" fill="#c9a7ff" />
          <circle cx="65" cy="70" r="1.5" fill="#c9a7ff" />
        </g>
      );
    default:
      return null;
  }
}

function Hair({ skin, hair }) {
  return (
    <g>
      <path d="M27 58 C24 22, 96 22, 93 58 C86 44, 72 38, 60 38 C48 38, 34 44, 27 58 Z" fill={hair} />
      <circle cx="30" cy="46" r="8" fill={hair} />
      <circle cx="90" cy="46" r="8" fill={hair} />
    </g>
  );
}

function Accessory({ kind, accent }) {
  switch (kind) {
    case "nightcap":
      return (
        <g>
          <path d="M31 42 C38 12, 72 6, 100 28 C78 28, 56 34, 31 42 Z" fill={accent} />
          <path d="M29 43 Q60 28 91 41" stroke="#fff" strokeWidth="7" strokeLinecap="round" fill="none" />
          <circle cx="100" cy="28" r="6.5" fill="#fff" />
        </g>
      );
    case "party":
      return (
        <g transform="rotate(-8 60 32)">
          <polygon points="45,34 60,2 75,34" fill={accent} />
          <circle cx="57" cy="20" r="2.4" fill="#fff" />
          <circle cx="64" cy="26" r="2.4" fill="#fff" />
          <circle cx="54" cy="29" r="2" fill="#fff" />
          <circle cx="60" cy="2" r="4.2" fill="#f4b942" />
        </g>
      );
    case "explorer":
      return (
        <g>
          <ellipse cx="60" cy="33" rx="36" ry="7" fill="#c8a26b" />
          <path d="M38 33 Q38 8 60 8 Q82 8 82 33 Z" fill="#d8b57c" />
          <rect x="38" y="24" width="44" height="6" fill={accent} />
        </g>
      );
    case "glasses":
      return (
        <g fill="rgba(255,255,255,0.22)" stroke={INK} strokeWidth="2.4">
          <circle cx="48" cy="56" r="9.5" />
          <circle cx="72" cy="56" r="9.5" />
          <path d="M57.5 56 L62.5 56" fill="none" />
        </g>
      );
    case "bow":
    default:
      return (
        <g>
          <polygon points="84,34 98,26 98,44" fill={accent} />
          <polygon points="84,34 70,26 70,44" fill={accent} />
          <circle cx="84" cy="34" r="4.5" fill="#fff" opacity="0.9" />
        </g>
      );
  }
}

/**
 * A little cartoon doll for the story's character. Species comes from the
 * story topic/description, colours from the name, accessory from the tone.
 */
export default function CharacterDoll({ character, topic, tone, size = 120 }) {
  const name = character?.name || "Friend";
  const species = detectSpecies(topic, character?.description);
  const base = PALETTE[species];
  const h = hash(name);
  const accent = ACCENTS[h % ACCENTS.length];

  const p = { ...base };
  let skin = p.body;
  let hair = HAIR[h % HAIR.length];
  if (species === "kid") {
    skin = SKIN[h % SKIN.length];
    p.body = skin;
    p.belly = skin;
  }
  const bodyFill = species === "kid" ? accent : p.body;

  let accessory = TONE_ACCESSORY[tone] || "bow";
  if (HATS.includes(accessory) && NO_HAT.includes(species)) accessory = "bow";

  const isOwl = species === "owl";
  const isRobot = species === "robot";

  return (
    <div style={{ width: size, height: size * (140 / 120), flex: "0 0 auto" }}>
      <style>{CSS}</style>
      <svg viewBox="0 0 120 140" width="100%" height="100%" role="img" aria-label={`Cartoon ${species} named ${name}`}>
        <ellipse cx="60" cy="136" rx="30" ry="3.5" fill="#000" opacity="0.18" />
        <g className="tt-doll-bob">
          {accessory === "cape" && (
            <path d="M36 92 Q60 86 84 92 L98 134 Q60 126 22 134 Z" fill="#e5534b" />
          )}
          {species === "fox" && (
            <g>
              <ellipse cx="98" cy="116" rx="13" ry="8" fill={p.body} transform="rotate(-35 98 116)" />
              <ellipse cx="106" cy="107" rx="6" ry="4.5" fill="#fff" transform="rotate(-35 106 107)" />
            </g>
          )}
          {species === "dragon" && (
            <g fill={p.dark}>
              <path d="M38 98 Q8 78 12 112 Q26 108 40 118 Z" />
              <path d="M82 98 Q112 78 108 112 Q94 108 80 118 Z" />
              <path d="M84 124 Q108 130 112 118 L104 118 Q100 124 84 120 Z" />
            </g>
          )}
          {species === "unicorn" && <ellipse cx="90" cy="122" rx="9" ry="14" fill={accent} transform="rotate(-25 90 122)" />}
          {species === "lion" && <circle cx="90" cy="128" r="5" fill={p.inner} />}
          {species === "rabbit" && <circle cx="86" cy="126" r="7" fill="#fff" stroke="#e8dccf" strokeWidth="1" />}

          {isRobot ? (
            <g>
              <rect x="38" y="88" width="44" height="42" rx="9" fill={p.body} />
              <rect x="48" y="98" width="24" height="16" rx="4" fill={p.belly} />
              <circle cx="60" cy="106" r="3" fill={p.inner} />
              <rect x="22" y="94" width="12" height="26" rx="6" fill={p.dark} />
              <rect x="86" y="94" width="12" height="26" rx="6" fill={p.dark} />
              <rect x="42" y="128" width="14" height="8" rx="4" fill={p.dark} />
              <rect x="64" y="128" width="14" height="8" rx="4" fill={p.dark} />
            </g>
          ) : (
            <g>
              <ellipse cx="60" cy="112" rx="24" ry="22" fill={bodyFill} />
              {species !== "kid" && <ellipse cx="60" cy="116" rx="15" ry="14" fill={p.belly} opacity={isOwl ? 1 : 0.9} />}
              {isOwl && (
                <path d="M52 108 q4 5 8 0 M60 108 q4 5 8 0 M56 117 q4 5 8 0" stroke={p.dark} strokeWidth="1.6" fill="none" strokeLinecap="round" />
              )}
              <ellipse cx="46" cy="133" rx="11" ry="6" fill={species === "kid" ? "#3b3350" : p.dark} />
              <ellipse cx="74" cy="133" rx="11" ry="6" fill={species === "kid" ? "#3b3350" : p.dark} />
              <ellipse cx="33" cy="108" rx="7" ry="13" transform="rotate(18 33 108)" fill={isOwl ? p.dark : bodyFill} />
              <ellipse cx="87" cy="108" rx="7" ry="13" transform="rotate(-18 87 108)" fill={isOwl ? p.dark : bodyFill} />
              {species === "kid" && (
                <g fill={skin}>
                  <circle cx="29" cy="119" r="5" />
                  <circle cx="91" cy="119" r="5" />
                </g>
              )}
            </g>
          )}

          {accessory === "cape" && <circle cx="60" cy="92" r="3.8" fill="#f4b942" />}

          <Behind species={species} p={p} accent={accent} />

          {isRobot ? (
            <g>
              <line x1="60" y1="28" x2="60" y2="14" stroke={p.dark} strokeWidth="3" strokeLinecap="round" />
              <circle cx="60" cy="12" r="5" fill={accent} />
              <rect x="28" y="28" width="64" height="58" rx="14" fill={p.body} />
              <rect x="22" y="48" width="8" height="18" rx="4" fill={p.dark} />
              <rect x="90" y="48" width="8" height="18" rx="4" fill={p.dark} />
              <rect x="36" y="40" width="48" height="34" rx="10" fill="#27324a" />
            </g>
          ) : (
            <circle cx="60" cy="58" r="32" fill={isOwl ? p.body : skin === p.body ? p.body : skin} />
          )}

          {species === "kid" && <Hair skin={skin} hair={hair} />}

          <Face species={species} p={p} />

          {isOwl ? (
            <g>
              <circle cx="46" cy="56" r="14" fill={p.belly} />
              <circle cx="74" cy="56" r="14" fill={p.belly} />
              <g className="tt-doll-eyes">
                <circle cx="46" cy="56" r="8.5" fill="#fff" />
                <circle cx="74" cy="56" r="8.5" fill="#fff" />
                <circle cx="47" cy="57" r="5" fill={INK} />
                <circle cx="73" cy="57" r="5" fill={INK} />
                <circle cx="48.5" cy="55" r="1.6" fill="#fff" />
                <circle cx="74.5" cy="55" r="1.6" fill="#fff" />
              </g>
              <polygon points="56,64 64,64 60,75" fill="#f2a65a" />
            </g>
          ) : isRobot ? (
            <g className="tt-doll-eyes">
              <rect x="42" y="50" width="11" height="12" rx="3" fill={p.inner} />
              <rect x="67" y="50" width="11" height="12" rx="3" fill={p.inner} />
              <path d="M50 68 Q60 74 70 68" stroke={p.inner} strokeWidth="2.6" fill="none" strokeLinecap="round" />
            </g>
          ) : (
            <g>
              <g className="tt-doll-eyes">
                <circle cx="48" cy="56" r="5" fill={INK} />
                <circle cx="72" cy="56" r="5" fill={INK} />
                <circle cx="49.6" cy="54.2" r="1.7" fill="#fff" />
                <circle cx="73.6" cy="54.2" r="1.7" fill="#fff" />
              </g>
              <circle cx="38" cy="67" r="6" fill="#ff9fb2" opacity="0.5" />
              <circle cx="82" cy="67" r="6" fill="#ff9fb2" opacity="0.5" />
              {species !== "elephant" && species !== "rabbit" && (
                <path d="M54 76 Q60 81 66 76" stroke={INK} strokeWidth="2" fill="none" strokeLinecap="round" />
              )}
              {species === "rabbit" && (
                <path d="M56 74 Q60 78 60 76 Q60 78 64 74" stroke={INK} strokeWidth="1.6" fill="none" strokeLinecap="round" />
              )}
              {species === "elephant" && (
                <path d="M62 72 Q66 76 68 72" stroke={INK} strokeWidth="1.6" fill="none" strokeLinecap="round" opacity="0" />
              )}
            </g>
          )}

          <Accessory kind={accessory === "cape" ? "none" : accessory} accent={accent} />
        </g>
      </svg>
    </div>
  );
}