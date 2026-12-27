
import { useState } from 'react'

function Repositories({
  repositories,
  loading,
  scanningId,
  historyLoadingId,
  scanHistory,
  onUpload,
  onRefresh,
  onStartScan,
  onLoadHistory,
}) {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)

  async function handleUpload(event) {
    setUploading(true)

    try {
      await onUpload(event, file)
      setFile(null)
      event.target.reset()
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="page-content">
      <div className="page-heading">
        <h1>Repositories</h1>
        <p>Upload and manage your code repositories.</p>
      </div>

      <div className="content-card">
        <h2>Upload Repository</h2>
        <p>Select a ZIP file containing your project.</p>

        <form onSubmit={handleUpload}>
          <input
            type="file"
            accept=".zip,application/zip"
            onChange={(event) => setFile(event.target.files[0])}
          />

          <button type="submit" disabled={uploading || !file}>
            {uploading ? 'Uploading...' : 'Upload Repository'}
          </button>
        </form>
      </div>

      <div className="content-card">
        <div className="section-heading">
          <div>
            <h2>Your Repositories</h2>
            <p>Repositories stored in your database.</p>
          </div>

          <button
            type="button"
            onClick={onRefresh}
            disabled={loading}
          >
            {loading ? 'Loading...' : 'Refresh'}
          </button>
        </div>

        {loading ? (
          <p>Loading repositories...</p>
        ) : repositories.length === 0 ? (
          <p>No repositories uploaded yet.</p>
        ) : (
          <div className="repository-list">
            {repositories.map((repo) => (
              <article
                className="repository-card"
                key={repo.repository_id}
              >
                <h3>Repository</h3>

                <p>ID: {repo.repository_id}</p>
                <p>{repo.total_files} files</p>

                <p>
                  {repo.created_at
                    ? new Date(repo.created_at).toLocaleString()
                    : 'Date unavailable'}
                </p>

                <div className="repository-actions">
                  <button
                    type="button"
                    onClick={() => onStartScan(repo.repository_id)}
                    disabled={scanningId !== null}
                  >
                    {scanningId === repo.repository_id
                      ? 'Scanning...'
                      : 'Start Scan'}
                  </button>

                  <button
                    type="button"
                    onClick={() => onLoadHistory(repo.repository_id)}
                    disabled={historyLoadingId === repo.repository_id}
                  >
                    {historyLoadingId === repo.repository_id
                      ? 'Loading History...'
                      : 'View Scan History'}
                  </button>
                </div>

                {scanHistory[repo.repository_id] && (
                  <p>
                    Saved scans: {scanHistory[repo.repository_id].length}
                  </p>
                )}
              </article>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Repositories
