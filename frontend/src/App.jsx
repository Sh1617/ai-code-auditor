import { useEffect, useState } from 'react'
import {
  BrowserRouter,
  Routes,
  Route,
} from 'react-router-dom'

import Sidebar from './components/Sidebar'
import Overview from './pages/Overview'
import Repositories from './pages/Repositories'
import ScanResults from './pages/ScanResults'
import ScanHistory from './pages/ScanHistory'
import Settings from './pages/Settings'

import Home from './pages/Home'
import NewScan from './pages/NewScan'
import RepositoryDetails from './pages/RepositoryDetails'
import NotFound from './pages/NotFound'

import './App.css'

const API_URL = 'http://127.0.0.1:8000'

function App() {
  const [repositories, setRepositories] = useState([])
  const [scanResults, setScanResults] = useState({})
  const [scanHistory, setScanHistory] = useState({})
  const [selectedRepositoryId, setSelectedRepositoryId] = useState(null)

  const [loading, setLoading] = useState(false)
  const [scanningId, setScanningId] = useState(null)
  const [historyLoadingId, setHistoryLoadingId] = useState(null)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  async function loadRepositories() {
    setLoading(true)
    setError('')

    try {
      const response = await fetch(
        `${API_URL}/api/repository/repositories`
      )

      if (!response.ok) {
        throw new Error('Could not load repositories')
      }

      const data = await response.json()
      setRepositories(data.repositories || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function uploadRepository(event, file) {
    event.preventDefault()

    if (!file) {
      setError('Please select a ZIP file first.')
      return
    }

    if (!file.name.toLowerCase().endsWith('.zip')) {
      setError('Only ZIP files are supported.')
      return
    }

    setError('')
    setMessage('')

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch(
        `${API_URL}/api/repository/upload-zip`,
        {
          method: 'POST',
          body: formData,
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Repository upload failed')
      }

      setMessage('Repository uploaded successfully!')
      await loadRepositories()
    } catch (err) {
      setError(err.message)
    }
  }

  async function startScan(repositoryId) {
    setScanningId(repositoryId)
    setSelectedRepositoryId(repositoryId)
    setError('')
    setMessage('')

    try {
      const response = await fetch(
        `${API_URL}/api/repository/scan-all/${repositoryId}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Scan failed')
      }

      setScanResults((previous) => ({
        ...previous,
        [repositoryId]: data,
      }))

      setMessage('Repository scan completed successfully!')
    } catch (err) {
      setError(err.message)
    } finally {
      setScanningId(null)
    }
  }

  async function loadScanHistory(repositoryId) {
    setHistoryLoadingId(repositoryId)
    setSelectedRepositoryId(repositoryId)
    setError('')

    try {
      const response = await fetch(
        `${API_URL}/api/repository/scan-history/${repositoryId}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not load scan history')
      }

      setScanHistory((previous) => ({
        ...previous,
        [repositoryId]: data.scan_history || [],
      }))
    } catch (err) {
      setError(err.message)
    } finally {
      setHistoryLoadingId(null)
    }
  }

  async function loadPreviousScan(repositoryId, scanId) {
    setSelectedRepositoryId(repositoryId)
    setError('')
    setMessage('Loading previous scan...')

    try {
      const response = await fetch(
        `${API_URL}/api/repository/scan-details/${scanId}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not load scan details')
      }

      // Normalize saved scan data for the Scan Results page.
      const previousScan = {
        ...data,
        findings: data.findings || data.results?.findings || [],
        total_findings:
          data.total_findings ?? data.results?.total_findings ?? 0,
        severity_summary:
          data.severity_summary || data.results?.severity_summary || {},
      }

      setScanResults((previous) => ({
        ...previous,
        [repositoryId]: previousScan,
      }))

      setMessage('Previous scan details loaded successfully!')
    } catch (err) {
      setError(err.message)
      setMessage('')
    }
  }

  useEffect(() => {
    loadRepositories()
  }, [])

  useEffect(() => {
    repositories.forEach((repo) => {
      if (!scanHistory[repo.repository_id]) {
        loadScanHistory(repo.repository_id)
      }
    })
  }, [repositories])

  return (
    <BrowserRouter>
      <div className="dashboard-layout">
        <Sidebar />

        <main className="main-content">
          {message && (
            <p className="success-message">{message}</p>
          )}

          {error && (
            <p className="error-message">{error}</p>
          )}

          <Routes>
            <Route
              path="/overview"
              element={
                <Overview
                  repositories={repositories}
                  scanResults={scanResults}
                  scanHistory={scanHistory}
                />
              }
            />

            <Route
              path="/repositories"
              element={
                <Repositories
                  repositories={repositories}
                  loading={loading}
                  scanningId={scanningId}
                  historyLoadingId={historyLoadingId}
                  scanHistory={scanHistory}
                  onRefresh={loadRepositories}
                  onStartScan={startScan}
                  onLoadHistory={loadScanHistory}
                />
              }
            />

            <Route
              path="/scan-results"
              element={
                <ScanResults
                  repositories={repositories}
                  scanResults={scanResults}
                  selectedRepositoryId={selectedRepositoryId}
                />
              }
            />

            <Route
              path="/scan-history"
              element={
                <ScanHistory
                  repositories={repositories}
                  scanHistory={scanHistory}
                  historyLoadingId={historyLoadingId}
                  onLoadHistory={loadScanHistory}
                  onViewDetails={loadPreviousScan}
                />
              }
            />

            <Route path="/" element={<Home />} />
            <Route path="/new-scan" element={<NewScan apiUrl={API_URL} onUpload={uploadRepository} onRefresh={loadRepositories} />} />
            <Route path="/repositories/:id" element={<RepositoryDetails apiUrl={API_URL} scanningId={scanningId} onStartScan={startScan} />} />
            <Route path="*" element={<NotFound />} />

            <Route
              path="/settings"
              element={<Settings />}
            />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}

export default App