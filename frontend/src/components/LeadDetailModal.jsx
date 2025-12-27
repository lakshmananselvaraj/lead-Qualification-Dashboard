import { useEffect } from 'react'
import StatusBadge from './StatusBadge'
import EventTimeline from './EventTimeline'

export default function LeadDetailModal({ lead, onClose }) {
  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', handleEscape)
    return () => window.removeEventListener('keydown', handleEscape)
  }, [onClose])

  const formatDate = (dateString) => {
    const date = new Date(dateString)
    return new Intl.DateTimeFormat('en-US', {
      month: 'long',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    }).format(date)
  }

  const getScoreColor = (score) => {
    if (score >= 70) return 'text-red-400'
    if (score >= 40) return 'text-orange-400'
    return 'text-cyan-400'
  }

  const getScoreWidth = (score) => {
    return `${score}%`
  }

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      <div className="flex items-center justify-center min-h-screen px-4 pt-4 pb-20 text-center sm:p-0">
        <div 
          className="fixed inset-0 bg-black bg-opacity-75 transition-opacity"
          onClick={onClose}
        />

        <div className="relative inline-block align-bottom bg-dark-card rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-3xl sm:w-full border border-dark-border">
          <div className="bg-dark-card px-6 pt-6 pb-4">
            <div className="flex items-start justify-between mb-6">
              <div>
                <h3 className="text-2xl font-bold mb-2">{lead.company || 'Company Name'}</h3>
                <p className="text-gray-400">{lead.name} • {lead.email}</p>
              </div>
              <button
                onClick={onClose}
                className="text-gray-400 hover:text-white transition-colors"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="space-y-6">
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-dark-bg border border-dark-border rounded-lg p-4">
                  <div className="text-sm text-gray-400 mb-1">Lead Score</div>
                  <div className={`text-4xl font-bold ${getScoreColor(lead.score)}`}>
                    {lead.score}
                    <span className="text-lg text-gray-500">/100</span>
                  </div>
                  {lead.llm_confidence && (
                    <div className="mt-2 text-sm text-gray-400">
                      Confidence: <span className="text-white font-medium">{lead.llm_confidence}%</span>
                    </div>
                  )}
                  <div className="mt-3 bg-dark-border rounded-full h-2 overflow-hidden">
                    <div 
                      className={`h-full ${lead.score >= 70 ? 'bg-red-500' : lead.score >= 40 ? 'bg-orange-500' : 'bg-cyan-500'} transition-all duration-500`}
                      style={{ width: getScoreWidth(lead.score) }}
                    />
                  </div>
                </div>

                <div className="bg-dark-bg border border-dark-border rounded-lg p-4">
                  <div className="text-sm text-gray-400 mb-2">Classification</div>
                  <StatusBadge status={lead.status} />
                  <div className="mt-3 flex items-center gap-2">
                    {lead.source === 'email' ? (
                      <svg className="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                      </svg>
                    ) : (
                      <svg className="w-4 h-4 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                      </svg>
                    )}
                    <span className="text-sm text-gray-400">
                      Source: <span className="text-white font-medium">{lead.source === 'email' ? 'Email' : 'Form'}</span>
                    </span>
                  </div>
                </div>
              </div>

              {lead.email_subject && lead.source === 'email' && (
                <div className="bg-dark-bg border border-dark-border rounded-lg p-4">
                  <div className="text-sm text-gray-400 mb-1">Email Subject</div>
                  <div className="text-white font-medium">{lead.email_subject}</div>
                </div>
              )}

              {lead.intent_analysis && (
                <div className="bg-dark-bg border border-dark-border rounded-lg p-6">
                  <h4 className="text-lg font-semibold mb-4">Intent Analysis</h4>
                  <div className="grid grid-cols-2 gap-6">
                    <InfoItem 
                      label="Buying Intent" 
                      value={`${lead.intent_analysis.buying_intent || 0}%`}
                    />
                    <InfoItem 
                      label="Urgency" 
                      value={(lead.intent_analysis.urgency || 'unknown').toUpperCase()}
                    />
                    <InfoItem 
                      label="Project Scale" 
                      value={(lead.intent_analysis.project_scale || 'unknown').toUpperCase()}
                    />
                    <InfoItem 
                      label="Decision Maker" 
                      value={lead.intent_analysis.decision_maker ? 'YES' : 'NO'}
                    />
                    <InfoItem 
                      label="Recommended Action" 
                      value={(lead.intent_analysis.recommended_action || 'monitor').replace('_', ' ').toUpperCase()}
                    />
                  </div>
                  {lead.intent_analysis.key_signals && lead.intent_analysis.key_signals.length > 0 && (
                    <div className="mt-4">
                      <div className="text-sm text-gray-400 mb-2">Key Signals</div>
                      <div className="flex flex-wrap gap-2">
                        {lead.intent_analysis.key_signals.map((signal, idx) => (
                          <span key={idx} className="inline-flex items-center px-2.5 py-1 rounded-md text-xs font-medium bg-blue-900/30 text-blue-300 border border-blue-700/30">
                            {signal}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              <div className="bg-dark-bg border border-dark-border rounded-lg p-6">
                <h4 className="text-lg font-semibold mb-4">Lead Information</h4>
                <div className="grid grid-cols-2 gap-6">
                  <InfoItem label="Role" value={lead.role || 'N/A'} />
                  <InfoItem label="Company Type" value={lead.company_type || 'N/A'} />
                  <InfoItem label="Project Size" value={lead.project_size || 'N/A'} />
                  <InfoItem label="Active Projects" value={lead.active_projects || 'N/A'} />
                  <InfoItem label="Timeline" value={lead.timeline || 'N/A'} />
                  <InfoItem label="Created At" value={formatDate(lead.created_at)} />
                </div>
              </div>

              {lead.raw_message && (
                <div className="bg-dark-bg border border-dark-border rounded-lg p-6">
                  <h4 className="text-lg font-semibold mb-3">Message</h4>
                  <p className="text-gray-300 whitespace-pre-wrap">{lead.raw_message}</p>
                </div>
              )}

              <EventTimeline leadId={lead.id} />

              <div className="bg-dark-bg border border-dark-border rounded-lg p-6">
                <h4 className="text-lg font-semibold mb-4">Score Breakdown</h4>
                <div className="space-y-3">
                  <ScoreBreakdownItem
                    label="Role"
                    description={`${lead.role || 'Unknown'} role evaluation`}
                    maxScore={25}
                  />
                  <ScoreBreakdownItem
                    label="Project Size"
                    description={`${lead.project_size || 'Unknown'} project scale`}
                    maxScore={25}
                  />
                  <ScoreBreakdownItem
                    label="Timeline"
                    description={`${lead.timeline || 'Unknown'} urgency`}
                    maxScore={20}
                  />
                  <ScoreBreakdownItem
                    label="Company Profile"
                    description={`${lead.company_type || 'Unknown'} company analysis`}
                    maxScore={15}
                  />
                  <ScoreBreakdownItem
                    label="Buying Signals"
                    description="Intent and keyword analysis"
                    maxScore={15}
                  />
                </div>
              </div>
            </div>
          </div>

          <div className="bg-dark-hover px-6 py-4 flex justify-end">
            <button
              onClick={onClose}
              className="px-6 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg font-medium transition-colors"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

function InfoItem({ label, value }) {
  return (
    <div>
      <div className="text-sm text-gray-400 mb-1">{label}</div>
      <div className="text-white font-medium">{value}</div>
    </div>
  )
}

function ScoreBreakdownItem({ label, description, maxScore }) {
  return (
    <div className="flex items-center justify-between py-2 border-b border-dark-border last:border-0">
      <div>
        <div className="font-medium">{label}</div>
        <div className="text-sm text-gray-400">{description}</div>
      </div>
      <div className="text-gray-400 text-sm">Max: {maxScore} pts</div>
    </div>
  )
}
