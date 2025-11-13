import os, shutil
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from db import Base, engine, SessionLocal
from models import Track
from storage import UPLOADS_DIR, GEN_DIR
from analysis import analyze_audio
from prompts import build_music_prompt
from generation import MusicGenerator, LongFormMusicGenerator
from recommender import Recommender
from spotify import search_tracks as sp_search_tracks, download_preview, get_audio_features
from storage import UPLOADS_DIR


app = FastAPI(title="Synesthetic Spotify Backend")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"], allow_credentials=True)

Base.metadata.create_all(bind=engine)
MG = MusicGenerator()
REC = Recommender()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/tracks/upload")
async def upload_track(file: UploadFile = File(...), title: str = Form("Untitled"), artist: str = Form("")):
    dst = UPLOADS_DIR / file.filename
    with open(dst, "wb") as f:
        shutil.copyfileobj(file.file, f)
    meta = analyze_audio(str(dst))
    with SessionLocal() as db:
        t = Track(kind="original", title=title, artist=artist, path=str(dst),
                  duration=meta["duration"], bpm=meta["bpm"], key=meta["key"],
                  mood=meta["mood"], tags=",".join(meta["tags"]))
        db.add(t); db.commit(); db.refresh(t)
        return {"id": t.id, "meta": meta}

@app.get("/tracks")
def list_tracks():
    with SessionLocal() as db:
        rows = db.query(Track).order_by(Track.created_at.desc()).all()
        def rowdict(r):
            d = {k:getattr(r,k) for k in r.__dict__ if not k.startswith("_")}
            return d
        return [rowdict(r) for r in rows]

@app.post("/generate")
async def generate_from_track(
    source_id: int = Form(...),
    new_title: str = Form("My New Track"),
    style_hint: str = Form(""),
    target_duration_s: int = Form(180),
    use_longform: int = Form(1),
    spotify_track_id: str = Form("")
):
    with SessionLocal() as db:
        src = db.query(Track).filter(Track.id==source_id).first()
        if not src:
            return {"error":"source track not found"}
        meta = {"bpm": src.bpm, "key": src.key, "duration": src.duration, "mood": src.mood, "tags": src.tags.split(",")}
        sp_feats = get_audio_features(spotify_track_id) if spotify_track_id else None
        prompt = build_music_prompt(meta, user_title=new_title, user_style_hint=style_hint, sp_features=sp_feats)
        target_duration_s = max(30, min(int(target_duration_s), 600))
        # initialize generators if not already
        global MG, LFMG
        try:
            LFMG
        except NameError:
            LFMG = LongFormMusicGenerator()
        if use_longform:
            out_wav = LFMG.generate_longform(prompt, total_seconds=target_duration_s, segment_seconds=30, crossfade_ms=1200)
            duration = target_duration_s
        else:
            out_wav = MG.generate(prompt, duration=target_duration_s)
            duration = target_duration_s
        gen_name = f"{new_title.replace(' ','_')}_{source_id}_{target_duration_s}s.wav"
        final = GEN_DIR / gen_name
        import shutil
        shutil.move(out_wav, final)
        t = Track(kind="generated", title=new_title, artist="AI Composer", path=str(final),
                  duration=duration, bpm=meta["bpm"], key=meta["key"], mood=meta["mood"],
                  tags=src.tags, parent_id=src.id, prompt=prompt)
        db.add(t); db.commit(); db.refresh(t)
        return {"id": t.id, "path": t.path, "prompt": prompt, "duration": duration}
        meta = {"bpm": src.bpm, "key": src.key, "duration": src.duration, "mood": src.mood, "tags": src.tags.split(",")}
        prompt = build_music_prompt(meta, user_title=new_title, user_style_hint=style_hint)
        duration = int(min(max(meta["duration"], 15), 60))
        out_wav = MG.generate(prompt, duration=duration)
        gen_name = f"{new_title.replace(' ','_')}_{source_id}.wav"
        final = GEN_DIR / gen_name
        shutil.move(out_wav, final)
        t = Track(kind="generated", title=new_title, artist="AI Composer", path=str(final),
                  duration=duration, bpm=meta["bpm"], key=meta["key"], mood=meta["mood"],
                  tags=src.tags, parent_id=src.id, prompt=prompt)
        db.add(t); db.commit(); db.refresh(t)
        return {"id": t.id, "path": t.path, "prompt": prompt}

@app.get("/recommendations")
def recommendations(track_id: int):
    with SessionLocal() as db:
        base = db.query(Track).filter(Track.id==track_id).first()
        if not base: return {"items": []}
        all_gen = db.query(Track).filter(Track.kind=="generated").all()
        if not all_gen: return {"items": []}
        prompts = [f"{base.title} {base.mood} {base.key} {int(base.bpm)} BPM"]
        audio_paths = [t.path for t in all_gen]
        scores = REC.text_scores(prompts, audio_paths)[0]
        ranked = sorted(zip(all_gen, scores), key=lambda x: x[1], reverse=True)[:8]
        items = [{"id": r.id, "title": r.title, "score": float(s), "path": r.path} for r,s in ranked]
        return {"items": items}

@app.get("/")
def root():
    return {"ok": True}

@app.get("/spotify/search")
def spotify_search(q: str, limit: int = 10):
    try:
        items = sp_search_tracks(q, limit=limit)
        return {"items": items}
    except Exception as e:
        return {"error": str(e)}

@app.post("/spotify/import")
def spotify_import(track_id: str, title: str = "", artist: str = ""):
    # search the track to get preview_url
    items = sp_search_tracks(track_id, limit=1)
    if not items:
        return {"error": "track not found or no access"}
    info = items[0]
    preview = info.get("preview_url")
    if not preview:
        return {"error": "no preview available for this track"}
    # download preview (mp3) and store as upload
    filename = f"spotify_{info['id']}.mp3"
    dst = UPLOADS_DIR / filename
    p = download_preview(preview, dst)
    if p is None:
        return {"error": "failed to download preview"}
    # analyze and insert into library
    meta = analyze_audio(str(dst))
    t_title = title if title else info["name"]
    t_artist = artist if artist else info["artists"]
    with SessionLocal() as db:
        t = Track(kind="original", title=t_title, artist=t_artist, path=str(dst),
                  duration=meta["duration"], bpm=meta["bpm"], key=meta["key"],
                  mood=meta["mood"], tags=",".join(meta["tags"]))
        db.add(t); db.commit(); db.refresh(t)
        return {"id": t.id, "meta": meta, "title": t.title, "artist": t.artist}
