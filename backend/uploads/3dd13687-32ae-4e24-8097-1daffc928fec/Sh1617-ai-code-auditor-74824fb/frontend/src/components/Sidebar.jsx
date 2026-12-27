
import { NavLink } from 'react-router-dom'

function Sidebar() {
  const menuItems = [
    { path: '/', label: 'Overview', icon: 'OV' },
    { path: '/repositories', label: 'Repositories', icon: 'RE' },
    { path: '/scan-results', label: 'Scan Results', icon: 'SR' },
    { path: '/scan-history', label: 'Scan History', icon: 'SH' },
    { path: '/settings', label: 'Settings', icon: 'ST' },
  ]

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <span className="brand-icon">CA</span>
        <span>CodeAuditor</span>
      </div>

      <p className="sidebar-label">MAIN MENU</p>

      <nav className="sidebar-nav">
        {menuItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            end={item.path === '/'}
            className={({ isActive }) =>
              isActive ? 'nav-link active' : 'nav-link'
            }
          >
            <span className="nav-icon">{item.icon}</span>
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        AI-Powered Code Analysis
      </div>
    </aside>
  )
}

export default Sidebar
