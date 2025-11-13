import librosa, numpy as np
from typing import Dict

KEY_NAMES = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']

def detect_key(y, sr) -> str:
    # rough key estimate via chroma peak
    chroma = librosa.feature.chroma_stft(y=y, sr=sr)
    key_idx = int(np.argmax(chroma.mean(axis=1)))
    return KEY_NAMES[key_idx]

def analyze_audio(audio_path: str) -> Dict:
    y, sr = librosa.load(audio_path, sr=None, mono=True)
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    key = detect_key(y, sr)
    duration = librosa.get_duration(y=y, sr=sr)
    # simple mood tags from bpm + key mode
    mode = "major" if key in ['C','G','D','A','E','B','F#'] else "minor"
    mood = "chill" if tempo < 95 else ("groove" if tempo < 116 else "energetic")
    tags = [mood, mode, key]
    return {"bpm": float(tempo), "key": key, "duration": float(duration), "mood": mood, "tags": tags}
