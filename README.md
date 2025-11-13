# Synesthetic Spotify Clone — Full Stack

## Backend
See `backend/README.md` or run:
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install git+https://github.com/facebookresearch/audiocraft.git
uvicorn app:app --reload --port 8000
```

## Frontend
```bash
cd frontend
npm install
echo "VITE_API_URL=http://localhost:8000" > .env
npm run dev
```
