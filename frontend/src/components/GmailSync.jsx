import { useState, useEffect } from 'react'
import Button from './Button'
import Alert from './Alert'

export default function GmailSync({ onSyncComplete }) {
  const [syncing, setSyncing] = useState(false)
  const [status, setStatus] = useState(null)
  const [alert, setAlert] = useState(null)
  const [hoursBack, setHoursBack] = useState(24)

  const checkGmailStatus = async () => {
    try {
      const response = await fetch('/api/gmail/status')
      const data = await response.json()
      setStatus(data)
      return data
    } catch (error) {
      console.error('Failed to check Gmail status:', error)
      return null
    }
  }

  const handleAuthorize = () => {
    // Redirect current window to authorization endpoint
    // Backend will redirect to Google OAuth
    window.location.href = '/api/gmail/oauth/authorize'
  }

  const handleSync = async () => {
    setSyncing(true)
    setAlert(null)

    try {
      const response = await fetch(`/api/gmail/sync?max_results=10&hours_back=${hoursBack}`, {
        method: 'POST'
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || `HTTP ${response.status}`)
      }

      const data = await response.json()
      
      const processed = data.processed || data.emails_processed || 0
      const created = data.leads_created || 0
      
      setAlert({
        type: 'success',
        message: `✅ Sync completed! Processed ${processed} emails, created ${created} leads.`
      })

      // Call parent callback if provided
      if (onSyncComplete) {
        onSyncComplete(data)
      }

      // Refresh status
      await checkGmailStatus()
    } catch (error) {
      setAlert({
        type: 'error',
        message: `❌ Sync failed: ${error.message}`
      })
    } finally {
      setSyncing(false)
    }
  }

  // Check status on mount
  useEffect(() => {
    checkGmailStatus()
  }, [])

  const isReady = status?.gmail_enabled && status?.credentials_configured && status?.authorized

  return (
    <div className="bg-dark-card border border-dark-border rounded-lg p-6">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-lg font-bold mb-1">📧 Gmail Integration</h3>
          <p className="text-sm text-gray-400">
            Sync emails and automatically capture leads
          </p>
        </div>
        <button
          onClick={checkGmailStatus}
          className="text-sm text-blue-400 hover:text-blue-300"
          title="Refresh Status"
        >
          🔄 Refresh
        </button>
      </div>

      {/* Status Indicators */}
      <div className="space-y-2 mb-6">
        <StatusIndicator
          label="Gmail Enabled"
          status={status?.gmail_enabled}
        />
        <StatusIndicator
          label="Credentials Configured"
          status={status?.credentials_configured}
        />
        <StatusIndicator
          label="Authorized"
          status={status?.authorized}
        />
      </div>

      {/* Sync Controls */}
      <div className="space-y-4">
        {!isReady && (
          <div className="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-4">
            <p className="text-sm text-yellow-400 mb-3">
              ⚠️ Gmail is not fully configured. Please authorize access.
            </p>
            <Button onClick={handleAuthorize} variant="secondary" size="sm">
              🔐 Authorize Gmail
            </Button>
          </div>
        )}

        {isReady && (
          <>
            <div className="flex items-center space-x-4">
              <div className="flex-1">
                <label className="block text-sm font-medium mb-2">
                  Sync emails from last:
                </label>
                <select
                  value={hoursBack}
                  onChange={(e) => setHoursBack(Number(e.target.value))}
                  className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
                  disabled={syncing}
                >
                  <option value={1}>1 hour</option>
                  <option value={6}>6 hours</option>
                  <option value={12}>12 hours</option>
                  <option value={24}>24 hours (1 day)</option>
                  <option value={48}>48 hours (2 days)</option>
                  <option value={168}>1 week</option>
                </select>
              </div>

              <div className="pt-7">
                <Button
                  onClick={handleSync}
                  disabled={syncing}
                  isLoading={syncing}
                >
                  {syncing ? 'Syncing...' : '🔄 Sync Now'}
                </Button>
              </div>
            </div>

            <div className="text-xs text-gray-500">
              💡 Tip: Set up automated sync every 2-4 hours using a cron job or task scheduler
            </div>
          </>
        )}
      </div>

      {/* Alert Messages */}
      {alert && (
        <div className="mt-4">
          <Alert type={alert.type} message={alert.message} />
        </div>
      )}
    </div>
  )
}

function StatusIndicator({ label, status }) {
  const getStatusColor = () => {
    if (status === true) return 'text-green-400'
    if (status === false) return 'text-red-400'
    return 'text-gray-400'
  }

  const getStatusIcon = () => {
    if (status === true) return '✅'
    if (status === false) return '❌'
    return '⏳'
  }

  return (
    <div className="flex items-center justify-between text-sm">
      <span className="text-gray-300">{label}</span>
      <span className={getStatusColor()}>
        {getStatusIcon()} {status === null ? 'Loading...' : status ? 'Yes' : 'No'}
      </span>
    </div>
  )
}
