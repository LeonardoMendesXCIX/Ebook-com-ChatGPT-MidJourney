import React, { useState } from 'react'
import axios from 'axios'

export default function CreateForm(){
  const [title, setTitle] = useState('My AI eBook')
  const [prompt, setPrompt] = useState('Explique a história da inteligência artificial para iniciantes')
  const [author, setAuthor] = useState('Autor')
  const [creating, setCreating] = useState(false)
  const [ebookId, setEbookId] = useState<string | null>(null)

  async function handleCreate(e: any){
    e.preventDefault()
    setCreating(true)
    try{
      const res = await axios.post('/api/ebooks/create', { title, prompt, author })
      setEbookId(res.data.ebook_id)
    }catch(err){
      console.error(err)
      alert('Erro ao criar')
    }finally{
      setCreating(false)
    }
  }

  return (
    <form onSubmit={handleCreate} style={{ display: 'grid', gap: 8, maxWidth: 720 }}>
      <label>Title<input value={title} onChange={e=>setTitle(e.target.value)} /></label>
      <label>Author<input value={author} onChange={e=>setAuthor(e.target.value)} /></label>
      <label>Prompt<textarea value={prompt} onChange={e=>setPrompt(e.target.value)} rows={6} /></label>
      <button disabled={creating}>{creating? 'Gerando...':'Gerar eBook'}</button>
      {ebookId && <div>eBook criado: {ebookId}</div>}
    </form>
  )
}
