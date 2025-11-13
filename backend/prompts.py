from typing import Dict

KEY_NAMES = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']

def build_music_prompt(meta: Dict, user_title: str, user_style_hint: str = "", sp_features: Dict = None) -> str:
    mood = meta.get("mood", "atmospheric")
    tempo = int(meta.get("bpm", 100))
    key = meta.get("key", "C")

    # If Spotify audio features available, override/enrich
    if sp_features:
        tempo = int(sp_features.get("tempo", tempo))
        sp_key = sp_features.get("key", None)   # 0..11
        sp_mode = sp_features.get("mode", 1)    # 1 major, 0 minor
        if sp_key is not None and 0 <= sp_key < 12:
            key = KEY_NAMES[int(sp_key)]
        mood_tags = []
        if sp_features.get("energy", 0) > 0.6: mood_tags.append("energetic")
        if sp_features.get("valence", 0) < 0.4: mood_tags.append("moody")
        if sp_features.get("danceability", 0) > 0.6: mood_tags.append("groovy")
        if mood_tags: mood = ", ".join(mood_tags)

    core = (
        f"Original track titled '{user_title}'. Mood: {mood}. Tempo ≈ {tempo} BPM. Key center: {key}. "
        f"Structure: intro – build – chorus – bridge – outro with clear transitions every 16 bars. "
        f"Style: modern electronic + warm pads + subtle piano; evolving textures; avoid close melodic copies."
    )
    if user_style_hint:
        core += f" Hint: {user_style_hint}."
    return core
