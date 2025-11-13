import React from 'react'
export default function Player({track}:{track:any}){
  return (
    <div style={{display:'flex', alignItems:'center', gap:12, padding:'12px 16px', borderTop:'1px solid #eee'}}>
      <div style={{flex:1}}>{track ? `${track.title}` : 'No track selected'}</div>
    </div>
  )
}
