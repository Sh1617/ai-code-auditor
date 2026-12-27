
function Overview({ repositories, scanResults, scanHistory }) {
  const totalRepositories = repositories.length

  const totalScans = Object.values(scanHistory).reduce(
    (total, history) => total + history.length,
    0
  )

  let totalFindings = 0
  let criticalIssues = 0

  repositories.forEach((repo) => {
    const repositoryId = repo.repository_id
    const history = scanHistory[repositoryId] || []
    const currentScan = scanResults[repositoryId]

    if (currentScan) {
      totalFindings += currentScan.total_findings || 0
      criticalIssues += currentScan.severity_summary?.CRITICAL || 0
    } else if (history.length > 0) {
      const latestScan = history[0]

      totalFindings += latestScan.total_findings || 0
      criticalIssues += latestScan.severity_summary?.CRITICAL || 0
    }
  })

  return (
    <div className="page-content">
      <div className="page-heading">
        <h1>Overview</h1>
        <p>Welcome to your AI Code Auditor dashboard.</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Repositories</h3>
          <p>{totalRepositories}</p>
        </div>

        <div className="stat-card">
          <h3>Total Scans</h3>
          <p>{totalScans}</p>
        </div>

        <div className="stat-card">
          <h3>Total Findings</h3>
          <p>{totalFindings}</p>
        </div>

        <div className="stat-card">
          <h3>Critical Issues</h3>
          <p>{criticalIssues}</p>
        </div>
      </div>
    </div>
  )
}

export default Overview
