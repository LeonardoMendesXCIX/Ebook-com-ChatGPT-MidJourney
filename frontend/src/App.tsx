import React from 'react'
import CreateForm from './components/CreateForm'
import EbookList from './components/EbookList'

export default function App(){
  return (
    <div style={{ padding: 24 }}>
      <h1>AI eBook Generator</h1>
      <CreateForm />
      <hr />
      <EbookList />
    </div>
  )
}
