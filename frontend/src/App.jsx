
import { useEffect, useState } from 'react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

function App() {
  const [file, setFile] = useState(null)
  const [repositories, setRepositories] = useState([])
  const [loading, setLoading] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  async function loadRepositories() {
    setLoading(true)
    setError('')

    try {
      const response = await fetch(
        `${API_URL}/api/repository/repositories`
      )

      if (!response.ok) {
        throw new Error('Could not load repositories')
      }

      const data = await response.json()
      setRepositories(data.repositories || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function uploadRepository(event) {
    event.preventDefault()

    if (!file) {
      setError('Please select a ZIP file first.')
      return
    }

    if (!file.name.toLowerCase().endsWith('.zip')) {
      setError('Only ZIP files are supported.')
      return
    }

    setUploading(true)
    setError('')
    setMessage('')

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch(
        `${API_URL}/api/repository/upload-zip`,
        {
          method: 'POST',
          body: formData,
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Repository upload failed')
      }

      setMessage('Repository uploaded successfully!')
      setFile(null)
      event.target.reset()

      await loadRepositories()
    } catch (err) {
      setError(err.message)
    } finally {
      setUploading(false)
    }
  }

  useEffect(() => {
    loadRepositories()
  }, [])

  return (
    <main className="app-container">
      <header className="app-header">
        <div className="brand">
          <span className="brand-icon">⌘</span>
          <span>CodeAuditor</span>
        </div>

        <span className="status-indicator">
          <span className="status-dot"></span>
          AI Scanner
        </span>
      </header>

      <section className="hero-section">
        <p className="eyebrow">AI-POWERED CODE ANALYSIS</p>
        <h1>Find issues before they find you.</h1>
        <p className="hero-description">
          Upload your code repository and let AI analyze security
          vulnerabilities, bugs, and code quality issues.
        </p>
      </section>

      <section className="upload-section">
        <h2>Upload Repository</h2>
        <p>Select a ZIP file containing your project.</p>

        <form onSubmit={uploadRepository}>
          <div className="upload-box">
            <div className="upload-icon">↑</div>

            <label htmlFor="repository-file">
              Choose a ZIP file
            </label>

            <input
              id="repository-file"
              type="file"
              accept=".zip,application/zip"
              onChange={(event) => setFile(event.target.files[0])}
            />

            <span className="file-name">
              {file ? file.name : 'No file selected'}
            </span>
          </div>

          <button type="submit" disabled={uploading}>
            {uploading ? 'Uploading...' : 'Upload Repository'}
          </button>
        </form>

        {message && <p className="success-message">{message}</p>}
        {error && <p className="error-message">{error}</p>}
      </section>

      <section className="repositories-section">
        <div className="section-heading">
          <div>
            <h2>Your Repositories</h2>
            <p>Repositories stored in your database.</p>
          </div>

          <button
            type="button"
            className="refresh-button"
            onClick={loadRepositories}
            disabled={loading}
          >
            {loading ? 'Loading...' : 'Refresh'}
          </button>
        </div>

        {loading ? (
          <p className="empty-message">Loading repositories...</p>
        ) : repositories.length === 0 ? (
          <p className="empty-message">
            No repositories uploaded yet.
          </p>
        ) : (
          <div className="repository-list">
            {repositories.map((repo) => (
              <article
                className="repository-card"
                key={repo.repository_id}
              >
                <div>
                  <h3>Repository</h3>
                  <p>
                    ID: {repo.repository_id}
                  </p>
                  <span>{repo.total_files} files</span>
                </div>

                <time>
                  {repo.created_at
                    ? new Date(repo.created_at).toLocaleString()
                    : 'Date unavailable'}
                </time>
              </article>
            ))}
          </div>
        )}
      </section>

      <footer className="app-footer">
        AI Code Auditor · Automated Code Analysis
      </footer>
    </main>
  )
}

export default App
