"""
TinyTales — Pipeline Orchestrator (fully local, no external API)

Wires the 14 modules together. Model responsibilities per module:

  1  Story Writer          -> local instruct LLM (Qwen2.5, via transformers)
  2  Storyteller (TTS)      -> local MMS-TTS (Meta, per-language)
  3  Interactive Story      -> local instruct LLM
  4  Poem Writer            -> local instruct LLM
  5  Song/Lullaby Writer    -> local instruct LLM
  6  Character Creator      -> OUR OWN trained char-LSTM (name) + local LLM (bio)
  7  Moral Generator        -> local instruct LLM
  8  Multilingual Writer    -> local NLLB-200 translation model
  9  Voice Input            -> local Whisper (speech-to-text)
  10 Story Quiz             -> local instruct LLM
  11 Emotion/Tone           -> no model (prompt-engineering utility)
  12 Personalization        -> no model (prompt-engineering utility)
  13 Educational Stories    -> local instruct LLM
  14 Folktale Generator     -> local instruct LLM
"""

from .local_llm import LocalLLMClient
from .modules.name_generator import NameGenerator
from .modules.character_creator import CharacterCreator
from .modules.story_writer import StoryWriter
from .modules.poem_writer import PoemWriter
from .modules.song_writer import SongWriter
from .modules.moral_generator import MoralGenerator
from .modules.multilingual_writer import MultilingualWriter
from .modules.emotion_tone import EmotionTone
from .modules.personalization import ChildProfile
from .modules.educational_stories import EducationalStories
from .modules.folktale_generator import FolktaleGenerator
from .modules.interactive_story import InteractiveStory
from .modules.story_quiz import StoryQuiz
from .modules.storyteller import Storyteller
from .modules.voice_input import VoiceInput


class TinyTalesPipeline:
    def __init__(self):
        # This is the slow step on first run — the instruct LLM (a few GB)
        # downloads and caches under ~/.cache/huggingface. Later runs are fast.
        self.client = LocalLLMClient()
        self.name_generator = NameGenerator()

        self.character_creator = CharacterCreator(self.client, self.name_generator)
        self.story_writer = StoryWriter(self.client)
        self.poem_writer = PoemWriter(self.client)
        self.song_writer = SongWriter(self.client)
        self.moral_generator = MoralGenerator(self.client)
        self.educational = EducationalStories(self.client)
        self.folktale_generator = FolktaleGenerator(self.client)
        self.story_quiz = StoryQuiz(self.client)

        # These load their own separate specialist models, lazily/eagerly below
        self.multilingual_writer = MultilingualWriter()
        self.storyteller = Storyteller()

    def generate_story_journey(self, topic: str, tone: str = "adventure",
                                language: str = "English",
                                profile: ChildProfile = None,
                                num_quiz_questions: int = 5,
                                educational_subject: str = "science",
                                narrate: bool = True) -> dict:
        profile = profile or ChildProfile()
        tone_instruction = EmotionTone.instruction(tone)
        personalization_fragment = profile.as_prompt_fragment()

        character = self.character_creator.create(topic, age=profile.age)

        story_en = self.story_writer.write(
            topic=topic,
            character=character,
            tone_instruction=tone_instruction,
            personalization_fragment=personalization_fragment,
        )

        final_story = story_en
        if language.lower() != "english":
            final_story = self.multilingual_writer.translate(story_en, language)

        moral = self.moral_generator.extract(story_en)
        quiz = self.story_quiz.generate(final_story, num_questions=num_quiz_questions)
        educational_note = self.educational.explain(topic, subject=educational_subject)

        result = {
            "topic": topic,
            "character": character,
            "story": final_story,
            "story_english": story_en if language.lower() != "english" else None,
            "moral": moral,
            "quiz": quiz,
            "educational_note": educational_note,
            "language": language,
            "audio_path": None,
        }

        if narrate:
            result["audio_path"] = self.storyteller.narrate(final_story, language=language)

        return result

    def start_interactive_story(self, topic: str, tone: str = "adventure",
                                 profile: ChildProfile = None) -> tuple:
        profile = profile or ChildProfile()
        character = self.character_creator.create(topic, age=profile.age)
        tone_instruction = EmotionTone.instruction(tone)
        opening_context = (
            f"Topic: {topic}. Main character: {character['name']} — "
            f"{character['description']}. {tone_instruction} "
            f"{profile.as_prompt_fragment()}"
        )
        session = InteractiveStory(self.client)
        first_beat = session.start(opening_context)
        return session, first_beat

    def transcribe_voice_request(self, audio_filepath: str = None) -> str:
        vi = VoiceInput()
        if audio_filepath:
            return vi.from_audio_file(audio_filepath)
        return vi.from_microphone()

    def generate_folktale(self, culture_or_theme: str, tone: str = "happy") -> str:
        return self.folktale_generator.write(
            culture_or_theme, EmotionTone.instruction(tone)
        )

    def generate_poem(self, topic: str, tone: str = "happy",
                       profile: ChildProfile = None) -> str:
        profile = profile or ChildProfile()
        return self.poem_writer.write(
            topic, EmotionTone.instruction(tone), profile.as_prompt_fragment()
        )

    def generate_song(self, topic: str, style: str = "lullaby",
                       profile: ChildProfile = None) -> str:
        profile = profile or ChildProfile()
        return self.song_writer.write(topic, style, profile.as_prompt_fragment())
