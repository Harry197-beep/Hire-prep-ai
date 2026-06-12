import os, io, re, tempfile
from gtts import gTTS
from groq import Groq

try:
    from secrets_config import GROQ_API_KEY
except ImportError:
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

class VoiceHandler:
    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)

    def transcribe(self, audio_bytes: bytes) -> str:
        if not audio_bytes:
            return ""
        print(f"[Voice] Transcribing {len(audio_bytes)} bytes...")
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name
        try:
            with open(tmp_path, "rb") as f:
                result = self.client.audio.transcriptions.create(
                    model="whisper-large-v3-turbo",
                    file=("audio.wav", f, "audio/wav"),
                    response_format="text",
                )
            text = result if isinstance(result, str) else getattr(result, "text", "")
            print(f"[Voice] Got: {text}")
            return text.strip()
        except Exception as e:
            print(f"[Voice] Error: {e}")
            return f"[Error: {e}]"
        finally:
            try: os.unlink(tmp_path)
            except: pass

    def speak(self, text: str, lang: str = "en") -> bytes:
        clean = re.sub(r"<[^>]+>", "", text)
        clean = re.sub(r"\*+([^*]+)\*+", r"\1", clean)
        clean = re.sub(r"[^\x00-\x7F]+", "", clean).strip()[:500]
        if not clean:
            return b""
        try:
            buf = io.BytesIO()
            gTTS(text=clean, lang=lang).write_to_fp(buf)
            buf.seek(0)
            return buf.read()
        except Exception as e:
            print(f"[Voice] TTS error: {e}")
            return b""
