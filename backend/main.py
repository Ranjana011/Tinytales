"""
TinyTales — API Backend (FastAPI), fully local, no API key.

Run with:  uvicorn backend.main:app --reload --port 8000
(from the tinytales/ project root)

The pipeline (and its local models) loads ONCE, the first time any
endpoint is called. Subsequent requests are fast.
"""

import os
import sys
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pipeline import TinyTalesPipeline
from src.modules.personalization import ChildProfile

AUDIO_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "audio_output")
os.makedirs(AUDIO_DIR, exist_ok=True)

app = FastAPI(title="TinyTales API")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/audio", StaticFiles(directory=AUDIO_DIR), name="audio")

_pipeline = None
_interactive_sessions = {}


def get_pipeline() -> TinyTalesPipeline:
    global _pipeline
    if _pipeline is None:
        try:
            _pipeline = TinyTalesPipeline()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to load local models: {e}")
    return _pipeline


def _save_audio(audio_path: str) -> str:
    filename = os.path.basename(audio_path)
    target = os.path.join(AUDIO_DIR, filename)
    if os.path.abspath(audio_path) != os.path.abspath(target):
        os.replace(audio_path, target)
    return f"/audio/{filename}"


class ProfileIn(BaseModel):
    name: str = "friend"
    age: int = 6
    interests: list[str] = []


class StoryRequest(BaseModel):
    topic: str
    tone: str = "adventure"
    language: str = "English"
    profile: ProfileIn = ProfileIn()
    num_quiz_questions: int = 5
    educational_subject: str = "science"
    narrate: bool = True


class InteractiveStartRequest(BaseModel):
    topic: str
    tone: str = "adventure"
    profile: ProfileIn = ProfileIn()


class InteractiveChooseRequest(BaseModel):
    session_id: str
    choice: str


class PoemRequest(BaseModel):
    topic: str
    tone: str = "happy"
    profile: ProfileIn = ProfileIn()
    sing: bool = False
    language: str = "English"


class SongRequest(BaseModel):
    topic: str
    style: str = "lullaby"
    profile: ProfileIn = ProfileIn()
    sing: bool = False
    language: str = "English"


class FolktaleRequest(BaseModel):
    theme: str
    tone: str = "happy"


class WordTranslateRequest(BaseModel):
    word: str
    target_language: str


def _to_child_profile(p: ProfileIn) -> ChildProfile:
    return ChildProfile(name=p.name, age=p.age, interests=p.interests)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/story")
def create_story(req: StoryRequest):
    pipeline = get_pipeline()
    result = pipeline.generate_story_journey(
        topic=req.topic, tone=req.tone, language=req.language,
        profile=_to_child_profile(req.profile), num_quiz_questions=req.num_quiz_questions,
        educational_subject=req.educational_subject, narrate=req.narrate,
    )
    if result.get("audio_path"):
        result["audio_url"] = _save_audio(result["audio_path"])
    result.pop("audio_path", None)
    return result


@app.post("/api/interactive/start")
def interactive_start(req: InteractiveStartRequest):
    pipeline = get_pipeline()
    session, beat = pipeline.start_interactive_story(req.topic, tone=req.tone, profile=_to_child_profile(req.profile))
    session_id = str(uuid.uuid4())
    _interactive_sessions[session_id] = session
    return {"session_id": session_id, "beat": beat, "history": session.history}


@app.post("/api/interactive/choose")
def interactive_choose(req: InteractiveChooseRequest):
    session = _interactive_sessions.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found or expired.")
    beat = session.choose(req.choice)
    return {"beat": beat, "history": session.history}


@app.post("/api/poem")
def create_poem(req: PoemRequest):
    pipeline = get_pipeline()
    poem = pipeline.generate_poem(req.topic, tone=req.tone, profile=_to_child_profile(req.profile))
    result = {"poem": poem}
    if req.sing:
        audio_path = pipeline.storyteller.sing(poem, language=req.language, output_path="poem_audio.wav")
        result["audio_url"] = _save_audio(audio_path)
    return result


@app.post("/api/song")
def create_song(req: SongRequest):
    pipeline = get_pipeline()
    song = pipeline.generate_song(req.topic, style=req.style, profile=_to_child_profile(req.profile))
    result = {"song": song}
    if req.sing:
        audio_path = pipeline.storyteller.sing(song, language=req.language, output_path="song_audio.wav")
        result["audio_url"] = _save_audio(audio_path)
    return result


@app.post("/api/folktale")
def create_folktale(req: FolktaleRequest):
    pipeline = get_pipeline()
    tale = pipeline.generate_folktale(req.theme, tone=req.tone)
    return {"folktale": tale}


@app.post("/api/translate-word")
def translate_word(req: WordTranslateRequest):
    pipeline = get_pipeline()
    translation = pipeline.multilingual_writer.translate_word(req.word, req.target_language)
    return {"word": req.word, "language": req.target_language, "translation": translation}