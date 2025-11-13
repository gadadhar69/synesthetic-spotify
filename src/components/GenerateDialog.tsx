import React, { useEffect, useState } from 'react'
import { generateFromTrack, recommendations } from '../api'

export default function GenerateDialog({open,onClose,source,onDone}:{open:boolean; onClose:()=>void; source:any; onDone:()=>void}){
  const [title, setTitle] = useState('New Track')
  const [hint, setHint] = useState('warm pads, gentle piano, modern electronic')
  const [recs, setRecs] = useState<any[]>([])
  const [duration, setDuration] = useState(180)
  const [spotifyId, setSpotifyId] = useState('')
  const [longform, setLongform] = useState(true)

  useEffect(()=>{
    if(open && source){
      recommendations(source.id).then(r=> setRecs(r.items||[]))
    }
  },[open, source])

  async function onGenerate(){
    if(!source) return
    const fd = new FormData()
    fd.append('source_id', String(source.id))
    fd.append('new_title', title)
    fd.append('style_hint', hint)
    fd.append('target_duration_s', String(duration))
    fd.append('use_longform', longform ? '1' : '0')
    if(spotifyId) fd.append('spotify_track_id', spotifyId)
    const r = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/generate`, { method: 'POST', body: fd })
    const data = await r.json()
    if(data.error) alert(data.error)
    onDone()
    onClose()
  }

  if(!open) return null
  return (
    <div style={{position:'fixed', inset:0, background:'rgba(0,0,0,0.3)', display:'grid', placeItems:'center'}}>
      <div style={{background:'#fff', padding:16, width:560, borderRadius:8}}>
        <h3>Generate from: {source?.title}</h3>
        <label>New Title</label>
        <input value={title} onChange={e=>setTitle(e.target.value)} style={{width:'100%', marginBottom:8}}/>
        <label>Style Hint</label>
        <textarea value={hint} onChange={e=>setHint(e.target.value)} rows={3} style={{width:'100%'}}/>
        <div style={{display:'grid', gridTemplateColumns:'1fr 1fr', gap:12, margin:'8px 0'}}>
          <div>
            <label>Target Duration (seconds)</label>
            <input type="number" min={30} max={600} value={duration} onChange={e=>setDuration(parseInt(e.target.value||'180'))} style={{width:'100%'}}/>
          </div>
          <div>
            <label>Spotify Track ID (optional, for audio features)</label>
            <input value={spotifyId} onChange={e=>setSpotifyId(e.target.value)} placeholder="e.g. 3n3Ppam7vgaVa1iaRUc9Lp" style={{width:'100%'}}/>
          </div>
        </div>
        <div style={{margin:'6px 0'}}>
          <label><input type="checkbox" checked={longform} onChange={e=>setLongform(e.target.checked)}/> Use long-form stitching (2–10 min)</label>
        </div>
        <div style={{margin:'8px 0'}}>
          <strong>Model Recommendations</strong>
          <div style={{display:'flex', flexWrap:'wrap', gap:8, marginTop:8}}>
            {recs.map(x=> (
              <button key={x.id} onClick={()=> setHint(`${hint}; inspired by ${x.title}`)} style={{padding:'4px 8px'}}>
                {x.title} ({x.score.toFixed(2)})
              </button>
            ))}
          </div>
        </div>
        <div style={{display:'flex', justifyContent:'flex-end', gap:8}}>
          <button onClick={onClose}>Cancel</button>
          <button onClick={onGenerate}>Generate</button>
        </div>
      </div>
    </div>
  )
}
