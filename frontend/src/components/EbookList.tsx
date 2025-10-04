import React, { useEffect, useState } from 'react'
import axios from 'axios'

export default function EbookList(){
  const [list, setList] = useState<any[]>([])

  useEffect(()=>{
    async function load(){
      try{
        const res = await axios.get('/api/ebooks')
        setList(res.data)
      }catch(err){
        // ignore
      }
    }
    load()
  },[])

  return (
    <div>
      <h2>Meus eBooks</h2>
      <ul>
        {list.map(eb=> (
          <li key={eb.id}>{eb.title} - {eb.status} {eb.output_path && <a href={`/api/ebooks/download/${eb.id}`}>Download</a>}</li>
        ))}
      </ul>
    </div>
  )
}
