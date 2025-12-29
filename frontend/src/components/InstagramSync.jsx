import { useState, useEffect } from 'react'
import Button from './Button'
import Alert from './Alert'

export default function InstagramSync({ onSyncComplete }) {
  const [syncing, setSyncing] = useState(false)
  const [status, setStatus] = useState(null)
  const [alert, setAlert] = useState(null)
  const [hoursBack, setHoursBack] = useState(24)

  const checkInstagramStatus = async () => {
    try {
      const response = await fetch('/api/instagram/status')
      const data = await response.json()
      setStatus(data)
      return data
    } catch (error) {
      console.error('Failed to check Instagram status:', error)
      return null
    }
  }

  const handleSync = async () => {
    setSyncing(true)
    setAlert(null)

    try {
      const response = await fetch(`/api/instagram/sync?hours_back=${hoursBack}`, {
        method: 'POST'
      })

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`)
      }

      const data = await response.json()
      
      setAlert({
        type: 'success',
        message: `✅ Sync completed! Processed ${data.leads_processed} comments, created ${data.leads_created} leads.`
      })

      // Call parent callback if provided
      if (onSyncComplete) {
        onSyncComplete(data)
      }

      // Refresh status
      await checkInstagramStatus()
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
    checkInstagramStatus()
  }, [])

  const isReady = status?.instagram_enabled && status?.access_token_configured

  return (
    <div className="bg-dark-card border border-dark-border rounded-lg p-6">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-lg font-bold mb-1">📱 Instagram Integration</h3>
          <p className="text-sm text-gray-400">
            Sync comments and capture leads from Instagram
          </p>
        </div>
        <button
          onClick={checkInstagramStatus}
          className="text-sm text-blue-400 hover:text-blue-300"
          title="Refresh Status"
        >
          🔄 Refresh
        </button>
      </div>

      {/* Status Indicators */}
      <div className="space-y-2 mb-6">
        <StatusIndicator
          label="Instagram Enabled"
          status={status?.instagram_enabled}
        />
        <StatusIndicator
          label="Access Token Configured"
          status={status?.access_token_configured}
        />
      </div>

      {/* Sync Controls */}
      <div className="space-y-4">
        {!isReady && (
          <div className="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-4">
            <p className="text-sm text-yellow-400 mb-2">
              ⚠️ Instagram is not fully configured.
            </p>
            <p className="text-xs text-gray-400">
              Please set INSTAGRAM_ENABLED=true and INSTAGRAM_ACCESS_TOKEN in your .env file
            </p>
          </div>
        )}

        {isReady && (
          <>
            <div className="flex items-center space-x-4">
              <div className="flex-1">
                <label className="block text-sm font-medium mb-2">
                  Sync comments from last:
                </label>
                <select
                  value={hoursBack}
                  onChange={(e) => setHoursBack(Number(e.target.value))}
                  className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
                  disabled={syncing}
                >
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
              💡 Tip: Set up automated sync every 4-6 hours to capture new comments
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
