import React, { useRef, useState } from 'react'
import { uploadTrack } from '../api'

export default function TopBar({onUploaded}:{onUploaded:()=>void}){
  const fileRef = useRef<HTMLInputElement>(null)
  const [title, setTitle] = useState('My Upload')
  const [artist, setArtist] = useState('')
  const onPick = async (e:any)=>{
    const f = e.target.files?.[0]
    if(!f) return
    await uploadTrack(f, title, artist)
    onUploaded()
  }
  return (
    <div style={{display:'flex', alignItems:'center', gap:12, padding:'8px 16px', borderBottom:'1px solid #eee'}}>
      <strong>🎵 Synesthetic Spotify</strong>
      <input ref={fileRef} type='file' accept='audio/*' onChange={onPick}/>
      <input value={title} onChange={e=>setTitle(e.target.value)} placeholder='Title' />
      <input value={artist} onChange={e=>setArtist(e.target.value)} placeholder='Artist' />
    </div>
  )
}
