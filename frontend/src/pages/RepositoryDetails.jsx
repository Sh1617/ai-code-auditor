import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

export default function RepositoryDetails({ apiUrl, scanningId, onStartScan }) {
  const { id } = useParams()
  const navigate = useNavigate()
  const [repo, setRepo] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    setRepo(null)
    setError('')
    fetch(`${apiUrl}/api/repository/repository/${id}`)
      .then((res) => (res.ok ? res.json() : Promise.reject()))
      .then(setRepo)
      .catch(() => setError('Could not load this repository.'))
  }, [apiUrl, id])

  if (error) return <p className="error-message">{error} <Link to="/repositories">Back to repositories</Link></p>
  if (!repo) return <p>Loading...</p>

  async function scan() {
    await onStartScan(id)
    navigate('/scan-results')
  }

  return (
    <div>
      <div className="page-heading section-heading">
        <div><h1>Repository details</h1><p>{id}</p></div>
        <button onClick={scan} disabled={scanningId !== null}>{scanningId === id ? 'Scanning...' : 'Start scan'}</button>
      </div>
      <div className="content-card">
        <h2>{repo.total_files} files</h2>
        <div className="table-wrap">
          <table>
            <thead><tr><th>File</th><th>Type</th><th>Size (KB)</th></tr></thead>
            <tbody>
              {repo.files.map((f) => (
                <tr key={f.file}><td>{f.file}</td><td>{f.extension}</td><td>{(f.size / 1024).toFixed(1)}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}