import React, { useEffect, useState } from 'react'
import { listTracks } from './api'
import TopBar from './components/TopBar'
import TrackList from './components/TrackList'
import Player from './components/Player'
import GenerateDialog from './components/GenerateDialog'
import SpotifySearch from './components/SpotifySearch'

type Track = { id:number; kind:string; title:string; artist:string; path:string; created_at:string }

export default function App(){
  const [tracks, setTracks] = useState<Track[]>([])
  const [selected, setSelected] = useState<Track|null>(null)
  const [openGen, setOpenGen] = useState(false)
  const refresh = async()=> setTracks(await listTracks())
  useEffect(()=>{ refresh() },[])

  return (
    <div style={{display:'grid', gridTemplateRows:'56px 1fr 88px', height:'100vh'}}>
      <TopBar onUploaded={refresh}/>
      <div style={{display:'grid', gridTemplateColumns:'320px 1fr'}}>
        <div style={{display:'grid', gridTemplateRows:'1fr auto'}}>
          <TrackList tracks={tracks} onSelect={(t:any)=>{ setSelected(t) }} onGenerate={()=> setOpenGen(true)} />
          <SpotifySearch onImported={refresh} />
        </div>
        <div style={{padding:'24px'}}>
          {selected ? <audio src={selected.path} controls style={{width:'100%'}}/> : <p>Select a track…</p>}
        </div>
      </div>
      <Player track={selected}/>
      <GenerateDialog open={openGen} onClose={()=> setOpenGen(false)} source={selected} onDone={refresh}/>
    </div>
  )
}
