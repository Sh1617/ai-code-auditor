
import { useNavigate } from 'react-router-dom'

function ScanHistory({
  repositories,
  scanHistory,
  historyLoadingId,
  onLoadHistory,
  onViewDetails,
}) {
  const navigate = useNavigate()

  return (
    <div className="page-content">
      <div className="page-heading">
        <h1>Scan History</h1>
        <p>Review previous repository scans and their results.</p>
      </div>

      {repositories.length === 0 ? (
        <div className="content-card">
          <p>No repositories available.</p>
        </div>
      ) : (
        repositories.map((repo) => {
          const history = scanHistory[repo.repository_id]

          return (
            <div className="content-card" key={repo.repository_id}>
              <h2>Repository</h2>

              <p>Repository ID: {repo.repository_id}</p>

              <button
                type="button"
                onClick={() => onLoadHistory(repo.repository_id)}
                disabled={historyLoadingId === repo.repository_id}
              >
                {historyLoadingId === repo.repository_id
                  ? 'Loading...'
                  : 'Load Scan History'}
              </button>

              {history && (
                <div className="scan-history">
                  <h3>Previous Scans ({history.length})</h3>

                  {history.length === 0 ? (
                    <p>No previous scans found.</p>
                  ) : (
                    history.map((scan) => (
                      <div className="history-card" key={scan.scan_id}>
                        <h3>{scan.scan_type.toUpperCase()} Scan</h3>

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

                        <p>Scan ID: {scan.scan_id}</p>

                        <button
                          type="button"
                          onClick={async () => {
                            await onViewDetails(
                              repo.repository_id,
                              scan.scan_id
                            )
                            navigate('/scan-results')
                          }}
                        >
                          View Details
                        </button>
                      </div>
                    ))
                  )}
                </div>
              )}
            </div>
          )
        })
      )}
    </div>
  )
}

export default ScanHistory
