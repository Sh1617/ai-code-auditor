
import { useEffect, useState } from 'react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

function App() {
  const [file, setFile] = useState(null)
  const [repositories, setRepositories] = useState([])
  const [loading, setLoading] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [scanningId, setScanningId] = useState(null)
  const [scanResults, setScanResults] = useState({})
  const [scanHistory, setScanHistory] = useState({})
  const [historyLoadingId, setHistoryLoadingId] = useState(null)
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

  async function startScan(repositoryId) {
    setScanningId(repositoryId)
    setError('')
    setMessage('')

    try {
      const response = await fetch(
        `${API_URL}/api/repository/scan-all/${repositoryId}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Scan failed')
      }

      setScanResults((previous) => ({
        ...previous,
        [repositoryId]: data,
      }))

      setMessage('Repository scan completed successfully!')
    } catch (err) {
      setError(err.message)
    } finally {
      setScanningId(null)
    }
  }

  async function loadScanHistory(repositoryId) {
    setHistoryLoadingId(repositoryId)
    setError('')

    try {
      const response = await fetch(
        `${API_URL}/api/repository/scan-history/${repositoryId}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not load scan history')
      }

      setScanHistory((previous) => ({
        ...previous,
        [repositoryId]: data.scan_history || [],
      }))
    } catch (err) {
      setError(err.message)
    } finally {
      setHistoryLoadingId(null)
    }
  }

  async function loadPreviousScan(repositoryId, scanId) {
    setError('')
    setMessage('Loading previous scan...')

    try {
      const response = await fetch(
        `${API_URL}/api/repository/scan-details/${scanId}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not load scan details')
      }

      setScanResults((previous) => ({
        ...previous,
        [repositoryId]: data,
      }))

      setMessage('Previous scan details loaded successfully!')
    } catch (err) {
      setError(err.message)
      setMessage('')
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
          <p className="empty-message">
            Loading repositories...
          </p>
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

                <div className="repository-actions">
                  <button
                    type="button"
                    className="history-button"
                    onClick={() => loadScanHistory(repo.repository_id)}
                    disabled={historyLoadingId === repo.repository_id}
                  >
                    {historyLoadingId === repo.repository_id
                      ? 'Loading History...'
                      : 'View Scan History'}
                  </button>

                  {scanHistory[repo.repository_id] && (
                    <div className="scan-history">
                      <h3>
                        Scan History ({scanHistory[repo.repository_id].length})
                      </h3>

                      {scanHistory[repo.repository_id].length === 0 ? (
                        <p>No previous scans found.</p>
                      ) : (
                        scanHistory[repo.repository_id].map((scan) => (
                          <div className="history-card" key={scan.scan_id}>
                            <h4>
                              {scan.scan_type.toUpperCase()} Scan
                            </h4>

                            <p>Status: {scan.status}</p>

                            <p>Total Findings: {scan.total_findings}</p>

                            <p>
                              Critical: {scan.severity_summary?.CRITICAL ?? 0} |
                              High: {scan.severity_summary?.HIGH ?? 0} |
                              Medium: {scan.severity_summary?.MEDIUM ?? 0} |
                              Low: {scan.severity_summary?.LOW ?? 0}
                            </p>

                            <p>
                              Date: {new Date(scan.created_at).toLocaleString()}
                            </p>

                            <p className="history-id">
                              Scan ID: {scan.scan_id}
                            </p>

                            <button
                              type="button"
                              onClick={() =>
                                loadPreviousScan(
                                  repo.repository_id,
                                  scan.scan_id
                                )
                              }
                            >
                              View Details
                            </button>
                          </div>
                        ))
                      )}
                    </div>
                  )}

                  <button
                    type="button"
                    onClick={() => startScan(repo.repository_id)}
                    disabled={scanningId !== null}
                  >
                    {scanningId === repo.repository_id
                      ? 'Scanning...'
                      : 'Start Scan'}
                  </button>

                  {scanResults[repo.repository_id] && (
                    <div className="scan-results">
                      <h3>
                        Scan Results: {scanResults[repo.repository_id].total_findings} Findings
                      </h3>

                      {scanResults[repo.repository_id].findings?.map((finding, index) => (
                        <div className="finding-card" key={index}>
                          <div className="finding-header">
                            <h4>{finding.issue}</h4>

                            <span className={`severity ${finding.severity?.toLowerCase()}`}>
                              {finding.severity}
                            </span>
                          </div>

                          <p className="finding-description">
                            {finding.description}
                          </p>

                          <p className="finding-location">
                            File: {finding.file} | Line: {finding.line ?? 'N/A'}
                          </p>

                          {finding.ai_analysis && (
                            <div className="ai-details">
                              <h5>AI Explanation</h5>
                              <p>{finding.ai_analysis.explanation}</p>

                              <h5>Impact</h5>
                              <p>{finding.ai_analysis.impact}</p>

                              <h5>Suggested Fix</h5>
                              <p>{finding.ai_analysis.suggested_fix}</p>

                              {finding.ai_analysis.code_example && (
                                <>
                                  <h5>Code Example</h5>
                                  <pre>
                                    <code>{finding.ai_analysis.code_example}</code>
                                  </pre>
                                </>
                              )}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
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
