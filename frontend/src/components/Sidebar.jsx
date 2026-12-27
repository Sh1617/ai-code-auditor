import { NavLink, useLocation } from 'react-router-dom'

const items = [['/', 'Home'], ['/overview', 'Overview'], ['/new-scan', 'New Scan'], ['/repositories', 'Repositories'],
  ['/scan-results', 'Scan Results'], ['/scan-history', 'Scan History'], ['/settings', 'Settings']]

export default function Sidebar() {
  if (useLocation().pathname === '/') return null

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">Code<span>Auditor</span></div>
      <nav className="sidebar-nav">
        {items.map(([path, label]) => (
          <NavLink key={path} to={path} end={path === '/'} className="nav-link">{label}</NavLink>
        ))}
      </nav>
      <div className="sidebar-footer">AI-powered code analysis</div>
    </aside>
  )
}