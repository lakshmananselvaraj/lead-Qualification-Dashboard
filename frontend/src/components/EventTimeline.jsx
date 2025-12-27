import { useEffect, useState } from 'react'

export default function EventTimeline({ leadId }) {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchEvents()
  }, [leadId])

  const fetchEvents = async () => {
    try {
      setLoading(true)
      const response = await fetch(`/api/events/${leadId}`)
      if (response.ok) {
        const data = await response.json()
        setEvents(data)
      }
    } catch (error) {
      console.error('Error fetching events:', error)
    } finally {
      setLoading(false)
    }
  }

  const formatDate = (dateString) => {
    const date = new Date(dateString)
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    }).format(date)
  }

  const getEventIcon = (eventType) => {
    switch (eventType) {
      case 'hot_lead_detected':
        return (
          <div className="w-8 h-8 bg-red-500/20 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-red-400" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M12.395 2.553a1 1 0 00-1.45-.385c-.345.23-.614.558-.822.88-.214.33-.403.713-.57 1.116-.334.804-.614 1.768-.84 2.734a31.365 31.365 0 00-.613 3.58 2.64 2.64 0 01-.945-1.067c-.328-.68-.398-1.534-.398-2.654A1 1 0 005.05 6.05 6.981 6.981 0 003 11a7 7 0 1011.95-4.95c-.592-.591-.98-.985-1.348-1.467-.363-.476-.724-1.063-1.207-2.03zM12.12 15.12A3 3 0 017 13s.879.5 2.5.5c0-1 .5-4 1.25-4.5.5 1 .786 1.293 1.371 1.879A2.99 2.99 0 0113 13a2.99 2.99 0 01-.879 2.121z" clipRule="evenodd" />
            </svg>
          </div>
        )
      case 'nurture_started':
        return (
          <div className="w-8 h-8 bg-orange-500/20 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-orange-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
        )
      case 'lead_archived':
        return (
          <div className="w-8 h-8 bg-gray-500/20 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 8h14M5 8a2 2 0 110-4h14a2 2 0 110 4M5 8v10a2 2 0 002 2h10a2 2 0 002-2V8m-9 4h4" />
            </svg>
          </div>
        )
      case 'lead_created':
        return (
          <div className="w-8 h-8 bg-blue-500/20 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
          </div>
        )
      default:
        return (
          <div className="w-8 h-8 bg-cyan-500/20 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          </div>
        )
    }
  }

  const getEventTitle = (eventType) => {
    return eventType
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ')
  }

  if (loading) {
    return (
      <div className="bg-dark-bg border border-dark-border rounded-lg p-6">
        <h4 className="text-lg font-semibold mb-4">Event Timeline</h4>
        <div className="space-y-4">
          {[1, 2, 3].map(i => (
            <div key={i} className="animate-pulse flex gap-4">
              <div className="w-8 h-8 bg-dark-border rounded-full" />
              <div className="flex-1">
                <div className="h-4 bg-dark-border rounded w-1/3 mb-2" />
                <div className="h-3 bg-dark-border rounded w-1/2" />
              </div>
            </div>
          ))}
        </div>
      </div>
    )
  }

  if (events.length === 0) {
    return (
      <div className="bg-dark-bg border border-dark-border rounded-lg p-6">
        <h4 className="text-lg font-semibold mb-4">Event Timeline</h4>
        <p className="text-gray-400 text-sm">No events recorded yet</p>
      </div>
    )
  }

  return (
    <div className="bg-dark-bg border border-dark-border rounded-lg p-6">
      <h4 className="text-lg font-semibold mb-4">Event Timeline</h4>
      <div className="space-y-4">
        {events.map((event, index) => (
          <div key={event.id} className="flex gap-4">
            <div className="relative">
              {getEventIcon(event.event_type)}
              {index < events.length - 1 && (
                <div className="absolute top-8 left-4 w-px h-8 bg-dark-border" />
              )}
            </div>
            <div className="flex-1 pb-4">
              <div className="flex items-start justify-between">
                <div>
                  <div className="font-medium text-white">
                    {getEventTitle(event.event_type)}
                  </div>
                  {event.metadata && Object.keys(event.metadata).length > 0 && (
                    <div className="mt-1 text-sm text-gray-400">
                      {event.metadata.action && (
                        <span>Action: {event.metadata.action.replace('_', ' ')}</span>
                      )}
                      {event.metadata.priority && (
                        <span className="ml-3">
                          Priority: <span className={
                            event.metadata.priority === 'high' ? 'text-red-400' :
                            event.metadata.priority === 'medium' ? 'text-orange-400' :
                            'text-gray-400'
                          }>
                            {event.metadata.priority}
                          </span>
                        </span>
                      )}
                    </div>
                  )}
                </div>
                <div className="text-xs text-gray-500">
                  {formatDate(event.created_at)}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
