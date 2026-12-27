import { useState } from 'react'

function ScanResults({
  repositories,
  scanResults,
  selectedRepositoryId,
}) {
  const repositoryId =
    selectedRepositoryId || repositories[0]?.repository_id

  const scan = scanResults[repositoryId]
  const [level, setLevel] = useState('ALL')
  const shown = (scan?.findings || []).filter((f) => level === 'ALL' || f.severity?.toUpperCase() === level)

  return (
    <div className="page-content">
      <div className="page-heading">
        <h1>Scan Results</h1>
        <p>Review security vulnerabilities, bugs, and code quality issues.</p>
      </div>

      {!scan ? (
        <div className="content-card">
          <h2>No Scan Results Available</h2>
          <p>
            Go to Repositories and click Start Scan to analyze your code.
          </p>
        </div>
      ) : (
        <>
          <div className="content-card">
            <h2>Analysis Summary</h2>
            <p>Total Findings: {scan.total_findings || 0}</p>

            <p>
              Critical: {scan.severity_summary?.CRITICAL || 0} |
              High: {scan.severity_summary?.HIGH || 0} |
              Medium: {scan.severity_summary?.MEDIUM || 0} |
              Low: {scan.severity_summary?.LOW || 0}
            </p>
          </div>

          <div className="content-card">
            <h2>Analysis Findings</h2>
            <select aria-label="Filter by severity" value={level} onChange={(e) => setLevel(e.target.value)}>
              {['ALL', 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'ERROR', 'WARNING', 'INFO'].map((l) => <option key={l}>{l}</option>)}
            </select>

            {shown.length ? (
              shown.map((finding, index) => (
                <div className="finding-card" key={index}>
                  <div className="finding-header">
                    <h3>{finding.issue}</h3>

                    <span className={`severity ${finding.severity?.toLowerCase()}`}>
                      {finding.severity}
                    </span>
                  </div>

                  <p>{finding.description || finding.recommendation}</p>

                  <p>
                    File: {finding.file} | Line: {finding.line ?? 'N/A'}
                  </p>

                  {finding.ai_analysis && (
                    <div className="ai-details">
                      <h4>AI Explanation</h4>
                      <p>{finding.ai_analysis.explanation}</p>

                      <h4>Impact</h4>
                      <p>{finding.ai_analysis.impact}</p>

                      <h4>Suggested Fix</h4>
                      <p>{finding.ai_analysis.suggested_fix}</p>

                      {finding.ai_analysis.code_example && (
                        <>
                          <h4>Code Example</h4>
                          <pre>
                            <code>{finding.ai_analysis.code_example}</code>
                          </pre>
                        </>
                      )}
                    </div>
                  )}
                </div>
              ))
            ) : (
              <p>No findings available.</p>
            )}
          </div>
        </>
      )}
    </div>
  )
}

export default ScanResults