import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

export default function NewScan({ apiUrl, onUpload, onRefresh }) {
  const [file, setFile] = useState(null)
  const [url, setUrl] = useState('')
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  async function upload(event) {
    setBusy('zip')
    await onUpload(event, file)
    setBusy('')
  }

  async function importGithub(event) {
    event.preventDefault()
    setBusy('git')
    setError('')
    try {
      const res = await fetch(`${apiUrl}/api/repository/import-github`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: url.trim() }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Import failed')
      await onRefresh()
      navigate(`/repositories/${data.repository_id}`)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy('')
    }
  }

  return (
    <div>
      <div className="page-heading"><h1>New scan</h1><p>Add a repository by ZIP file or public GitHub URL.</p></div>
      {error && <p className="error-message">{error}</p>}
      <div className="two-col">
        <form className="content-card" onSubmit={upload}>
          <h2>Upload ZIP</h2><p>Up to 50 MB.</p>
          <input type="file" accept=".zip" onChange={(e) => setFile(e.target.files[0])} />
          <button disabled={!file || busy}>{busy === 'zip' ? 'Uploading...' : 'Upload repository'}</button>
        </form>
        <form className="content-card" onSubmit={importGithub}>
          <h2>Import from GitHub</h2><p>Public repositories only.</p>
          <input type="url" placeholder="https://github.com/owner/repo" value={url} onChange={(e) => setUrl(e.target.value)} />
          <button disabled={!url || busy}>{busy === 'git' ? 'Importing...' : 'Import repository'}</button>
        </form>
      </div>
    </div>
  )
}