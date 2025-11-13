import tempfile, os
from audiocraft.models import musicgen
from audiocraft.data.audio import audio_write
from pydub import AudioSegment

MUSICGEN_SIZE = os.getenv("MUSICGEN_SIZE", "medium")

class MusicGenerator:
    def __init__(self, model_size: str = MUSICGEN_SIZE):
        self.model = musicgen.MusicGen.get_pretrained(model_size)

    def generate(self, prompt: str, duration: int = 30, samplerate: int = 32000) -> str:
        self.model.set_generation_params(duration=duration)
        wav = self.model.generate([prompt])[0].cpu()
        out = tempfile.mktemp(suffix=".wav")
        audio_write(out[:-4], wav, samplerate, format="wav")
        return out

class LongFormMusicGenerator(MusicGenerator):
    def generate_longform(self, prompt: str, total_seconds: int = 180,
                          segment_seconds: int = 30, crossfade_ms: int = 1200,
                          samplerate: int = 32000) -> str:
        """Generate multiple segments and stitch with crossfades."""
        segments = []
        remaining = total_seconds
        while remaining > 0:
            d = min(segment_seconds, remaining)
            seg_wav = self.generate(prompt, duration=d, samplerate=samplerate)
            segments.append(AudioSegment.from_file(seg_wav))
            remaining -= d
        out = segments[0]
        for s in segments[1:]:
            out = out.append(s, crossfade=crossfade_ms)
        final = tempfile.mktemp(suffix=".wav")
        out.export(final, format="wav")
        return final
