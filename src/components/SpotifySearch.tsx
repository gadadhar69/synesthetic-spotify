import React, { useState } from 'react'
import { API } from '../api'

type Item = { id:string; name:string; artists:string; album:string; preview_url:string|null }

export default function SpotifySearch({onImported}:{onImported:()=>void}){
  const [q, setQ] = useState('')
  const [items, setItems] = useState<Item[]>([])
  const [loading, setLoading] = useState(false)
  async function onSearch(){
    if(!q.trim()) return
    setLoading(true)
    const r = await fetch(`${API}/spotify/search?q=${encodeURIComponent(q)}`)
    const data = await r.json()
    setItems(data.items||[])
    setLoading(false)
  }
  async function onImport(id:string, name:string, artists:string){
    const fd = new FormData()
    fd.append('track_id', id)
    fd.append('title', name)
    fd.append('artist', artists)
    const r = await fetch(`${API}/spotify/import`, { method: 'POST', body: fd })
    const data = await r.json()
    if(!data.error){ onImported() }
    else { alert(data.error) }
  }
  return (
    <div style={{padding:'8px', borderTop:'1px solid #eee'}}>
      <h3>Spotify Library Search (30s previews)</h3>
      <div style={{display:'flex', gap:8}}>
        <input value={q} onChange={e=>setQ(e.target.value)} placeholder='Search tracks or paste Spotify track id' style={{flex:1}}/>
        <button onClick={onSearch}>{loading? 'Searching…':'Search'}</button>
      </div>
      <ul style={{listStyle:'none', padding:0, marginTop:8}}>
        {items.map(it=> (
          <li key={it.id} style={{display:'flex', justifyContent:'space-between', alignItems:'center', padding:'6px 0'}}>
            <div>
              <div style={{fontWeight:600}}>{it.name}</div>
              <div style={{fontSize:12, opacity:0.7}}>{it.artists} — {it.album}</div>
              {!it.preview_url && <div style={{fontSize:12, color:'#b00'}}>No preview available</div>}
            </div>
            <div>
              <button onClick={()=> onImport(it.id, it.name, it.artists)} disabled={!it.preview_url}>Import</button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}
