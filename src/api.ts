export const API = (import.meta as any).env.VITE_API_URL || 'http://localhost:8000';

export async function uploadTrack(file: File, title: string, artist: string) {
  const fd = new FormData();
  fd.append('file', file);
  fd.append('title', title);
  fd.append('artist', artist);
  const r = await fetch(`${API}/tracks/upload`, { method: 'POST', body: fd });
  return r.json();
}

export async function listTracks() {
  const r = await fetch(`${API}/tracks`);
  return r.json();
}

export async function generateFromTrack(source_id: number, new_title: string, style_hint: string) {
  const fd = new FormData();
  fd.append('source_id', String(source_id));
  fd.append('new_title', new_title);
  fd.append('style_hint', style_hint);
  const r = await fetch(`${API}/generate`, { method: 'POST', body: fd });
  return r.json();
}

export async function recommendations(track_id: number) {
  const r = await fetch(`${API}/recommendations?track_id=${track_id}`);
  return r.json();
}
