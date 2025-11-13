# Synesthetic Spotify Backend

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install git+https://github.com/facebookresearch/audiocraft.git
cp .env.example .env
uvicorn app:app --reload --port 8000
```
