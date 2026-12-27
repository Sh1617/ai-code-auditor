
import { useState } from 'react'

function Settings() {
  const [preferences, setPreferences] = useState({
    autoRefresh: true,
    showAiAnalysis: true,
    confirmBeforeScan: true,
  })

  function handleToggle(setting) {
    setPreferences((previous) => ({
      ...previous,
      [setting]: !previous[setting],
    }))
  }

  return (
    <div className="page-content">
      <div className="page-heading">
        <h1>Settings</h1>
        <p>Manage your AI Code Auditor preferences.</p>
      </div>

      <div className="content-card">
        <h2>General Preferences</h2>
        <p>Customize how the dashboard behaves.</p>

        <div className="setting-item">
          <div>
            <h3>Auto Refresh</h3>
            <p>Enable automatic dashboard data refresh preferences.</p>
          </div>

          <input
            type="checkbox"
            checked={preferences.autoRefresh}
            onChange={() => handleToggle('autoRefresh')}
          />
        </div>

        <div className="setting-item">
          <div>
            <h3>Show AI Analysis</h3>
            <p>Display AI explanations and suggested fixes in scan results.</p>
          </div>

          <input
            type="checkbox"
            checked={preferences.showAiAnalysis}
            onChange={() => handleToggle('showAiAnalysis')}
          />
        </div>

        <div className="setting-item">
          <div>
            <h3>Confirm Before Scan</h3>
            <p>Enable confirmation preference before starting a scan.</p>
          </div>

          <input
            type="checkbox"
            checked={preferences.confirmBeforeScan}
            onChange={() => handleToggle('confirmBeforeScan')}
          />
        </div>
      </div>

      <div className="content-card">
        <h2>Scanner Information</h2>

        <div className="setting-info">
          <p><strong>Security Scanner:</strong> Bandit and Semgrep</p>
          <p><strong>Code Quality:</strong> Ruff</p>
          <p><strong>AI Analysis:</strong> Google Gemini</p>
          <p><strong>Workflow:</strong> LangGraph</p>
          <p><strong>Database:</strong> PostgreSQL</p>
        </div>
      </div>

      <div className="content-card">
        <h2>About CodeAuditor</h2>
        <p>
          CodeAuditor is an AI-powered code analysis platform
          that identifies security vulnerabilities, bugs, and
          code quality issues in software repositories.
        </p>
      </div>
    </div>
  )
}

export default Settings
