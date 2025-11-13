import os, time, requests, pathlib, shutil
from typing import Dict, List, Optional

SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID", "")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET", "")

_token_cache = {"access_token": None, "expires_at": 0}

def _get_token() -> str:
    global _token_cache
    if _token_cache["access_token"] and time.time() < _token_cache["expires_at"] - 30:
        return _token_cache["access_token"]
    r = requests.post(
        "https://accounts.spotify.com/api/token",
        data={"grant_type": "client_credentials"},
        auth=(SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET),
        timeout=15
    )
    r.raise_for_status()
    data = r.json()
    _token_cache["access_token"] = data["access_token"]
    _token_cache["expires_at"] = time.time() + data.get("expires_in", 3600)
    return _token_cache["access_token"]

def search_tracks(q: str, limit: int = 10) -> List[Dict]:
    tok = _get_token()
    r = requests.get(
        "https://api.spotify.com/v1/search",
        params={"q": q, "type": "track", "limit": limit},
        headers={"Authorization": f"Bearer {tok}"},
        timeout=15
    )
    r.raise_for_status()
    items = r.json().get("tracks", {}).get("items", [])
    results = []
    for it in items:
        results.append({
            "id": it["id"],
            "name": it["name"],
            "artists": ", ".join(a["name"] for a in it.get("artists", [])),
            "album": it.get("album", {}).get("name", ""),
            "preview_url": it.get("preview_url"),  # may be None
            "duration_ms": it.get("duration_ms", 0)
        })
    return results

def download_preview(preview_url: str, dst_path: pathlib.Path) -> Optional[pathlib.Path]:
    if not preview_url:
        return None
    r = requests.get(preview_url, stream=True, timeout=20)
    if r.status_code != 200:
        return None
    with open(dst_path, "wb") as f:
        shutil.copyfileobj(r.raw, f)
    return dst_path

def get_audio_features(track_id: str) -> Optional[Dict]:
    tok = _get_token()
    r = requests.get(
        f"https://api.spotify.com/v1/audio-features/{track_id}",
        headers={"Authorization": f"Bearer {tok}"},
        timeout=15
    )
    if r.status_code != 200:
        return None
    return r.json()
