import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <div className="content-card">
      <h1>Page not found</h1>
      <p>This address does not match any page.</p>
      <Link className="btn" to="/">Go to overview</Link>
    </div>
  )
}