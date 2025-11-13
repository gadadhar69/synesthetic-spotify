import React from 'react'

export default function TrackList({tracks,onSelect,onGenerate}:{tracks:any[];onSelect:(t:any)=>void;onGenerate:()=>void}){
  return (
    <div style={{borderRight:'1px solid #eee', padding:'8px', overflow:'auto'}}>
      <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
        <h3>Library</h3>
        <button onClick={onGenerate}>+ Generate</button>
      </div>
      <ul style={{listStyle:'none', padding:0, margin:0}}>
        {tracks.map(t=> (
          <li key={t.id} style={{padding:'8px', cursor:'pointer'}} onClick={()=> onSelect(t)}>
            <div style={{fontWeight:600}}>{t.title}</div>
            <div style={{fontSize:12, opacity:0.7}}>{t.kind} • {new Date(t.created_at).toLocaleString()}</div>
          </li>
        ))}
      </ul>
    </div>
  )
}
