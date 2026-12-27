import { Link } from 'react-router-dom'
import './Home.css'

const steps = [
  ['Add your code', 'Open New Scan. Upload a ZIP (up to 50 MB) or paste a public GitHub URL.'],
  ['Start the scan', 'Open Repositories and click Start Scan. Large projects take longer.'],
  ['Fix the findings', 'Open Scan Results, filter by severity and follow the suggested fixes.'],
  ['Track progress', 'Use Scan History to reopen earlier scans and compare them.'],
]

const features = [
  ['Secret detection', 'Catches hardcoded passwords, API keys and tokens.'],
  ['Security analysis', 'Scans for risky code with Bandit and Semgrep.'],
  ['Code quality', 'Flags bugs and messy code with Ruff.'],
  ['AI explanations', 'Google Gemini explains each issue and suggests a fix.'],
]

export default function Home() {
  return (
    <div className="lp">
      <header className="lp-nav">
        <strong>Code<span>Auditor</span></strong>
        <nav>
          <a href="#features">Features</a>
          <a href="#how">How to use</a>
          <a href="#about">About</a>
          <Link className="btn" to="/overview">Open dashboard</Link>
        </nav>
      </header>

      <section className="lp-hero">
        <div>
          <h1>Find risky code before it ships</h1>
          <p>Upload a project or paste a GitHub link. Get security issues, bugs and fixes in one report.</p>
          <div className="repository-actions">
            <Link className="btn" to="/new-scan">Start a scan</Link>
            <a className="btn ghost" href="#how">See how it works</a>
          </div>
        </div>
        <div className="lp-report" aria-label="Example report">
          <h3>Example report</h3>
          {[['critical', 'Exposed AWS access key'], ['high', 'Hardcoded password'], ['medium', 'Unused import']].map(([level, name]) => (
            <div className="setting-item" key={name}>
              <span>{name}</span><span className={`severity ${level}`}>{level.toUpperCase()}</span>
            </div>
          ))}
          <pre>password = os.getenv("DB_PASSWORD")</pre>
        </div>
      </section>

      <section id="features">
        <h2>What it does</h2>
        <div className="lp-grid">
          {features.map(([title, text]) => (
            <div className="content-card" key={title}><h3>{title}</h3><p className="muted">{text}</p></div>
          ))}
        </div>
      </section>

      <section id="how">
        <h2>How to use CodeAuditor</h2>
        <ol className="steps">
          {steps.map(([title, text]) => (
            <li className="content-card" key={title}><h3>{title}</h3><p className="muted">{text}</p></li>
          ))}
        </ol>
      </section>

      <section id="about" className="two-col content-card lp-about">
        <div>
          <h2>About CodeAuditor</h2>
          <p className="muted">CodeAuditor is an AI-powered tool that reviews your project code and reports problems before they reach your users. Results are sorted by severity, so you know what to fix first.</p>
        </div>
        <svg viewBox="0 0 320 220" width="100%" role="img" aria-label="Code is scanned and turned into a report">
          <rect x="10" y="30" width="130" height="160" rx="10" fill="#0b1f3a" />
          {[55, 75, 95, 115, 135, 155].map((y, i) => (
            <rect key={y} x={26 + (i % 3) * 10} y={y} width={90 - (i % 3) * 18} height="7" rx="3" fill={i === 2 ? '#d69a66' : '#5b7099'} />
          ))}
          <path d="M148 110h28m-9-9 9 9-9 9" fill="none" stroke="#9c5f28" strokeWidth="4" />
          <rect x="185" y="30" width="125" height="160" rx="10" fill="#fff" stroke="#dce2ec" strokeWidth="2" />
          {[55, 95, 135].map((y) => (
            <g key={y}>
              <circle cx="207" cy={y + 8} r="9" fill="#9c5f28" />
              <rect x="224" y={y} width="68" height="7" rx="3" fill="#0b1f3a" />
              <rect x="224" y={y + 12} width="48" height="6" rx="3" fill="#b9c4d8" />
            </g>
          ))}
        </svg>
      </section>

      <section className="lp-cta">
        <h2>Ready to check your code?</h2>
        <Link className="btn" to="/new-scan">Start a scan</Link>
      </section>
      <footer className="muted">CodeAuditor: AI-powered code analysis</footer>
    </div>
  )
}