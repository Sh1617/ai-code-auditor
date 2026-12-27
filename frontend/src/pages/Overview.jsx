import { Link } from 'react-router-dom'

export default function Overview({ repositories, scanResults, scanHistory }) {
  const latest = repositories
    .map((r) => scanResults[r.repository_id] || scanHistory[r.repository_id]?.[0])
    .filter(Boolean)
  const sum = (fn) => latest.reduce((t, s) => t + (fn(s) || 0), 0)
  const stats = [
    ['Repositories', repositories.length],
    ['Total scans', Object.values(scanHistory).reduce((t, h) => t + h.length, 0)],
    ['Open findings', sum((s) => s.total_findings)],
    ['Critical issues', sum((s) => s.severity_summary?.CRITICAL)],
  ]

  return (
    <div>
      <div className="page-heading section-heading">
        <div><h1>Overview</h1><p>Latest results across your repositories.</p></div>
        <Link className="btn" to="/new-scan">New scan</Link>
      </div>
      <div className="stats-grid">
        {stats.map(([label, value]) => (
          <div className="stat-card" key={label}><h3>{label}</h3><p>{value}</p></div>
        ))}
      </div>
      <div className="content-card">
        <h2>Recent repositories</h2>
        {repositories.length === 0 && <p>No repositories yet. Start a new scan to add one.</p>}
        {repositories.slice(0, 5).map((r) => (
          <div className="setting-item" key={r.repository_id}>
            <Link to={`/repositories/${r.repository_id}`}>{r.repository_id}</Link>
            <span className="muted">{r.total_files} files</span>
          </div>
        ))}
      </div>
    </div>
  )
}