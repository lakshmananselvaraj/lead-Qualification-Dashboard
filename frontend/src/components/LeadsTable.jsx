import StatusBadge from './StatusBadge'

export default function LeadsTable({ leads, onLeadClick }) {
  if (!leads || leads.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-400 text-lg">No leads found</p>
        <p className="text-gray-500 text-sm mt-2">Submit your first lead to get started</p>
      </div>
    )
  }

  const formatDate = (dateString) => {
    const date = new Date(dateString)
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    }).format(date)
  }

  return (
    <div className="overflow-x-auto scrollbar-thin">
      <table className="w-full">
        <thead>
          <tr className="border-b border-dark-border">
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
              Company
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
              Contact
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
              Score
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
              Status
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
              Source
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
              Created
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-dark-border">
          {leads.map((lead) => (
            <tr
              key={lead.id}
              onClick={() => onLeadClick(lead)}
              className="hover:bg-dark-hover cursor-pointer transition-colors"
            >
              <td className="px-4 py-4">
                <div className="font-medium">{lead.company || 'N/A'}</div>
                <div className="text-sm text-gray-400">{lead.role || 'Unknown'}</div>
              </td>
              <td className="px-4 py-4">
                <div className="font-medium">{lead.name || 'N/A'}</div>
                <div className="text-sm text-gray-400">{lead.email || 'N/A'}</div>
              </td>
              <td className="px-4 py-4">
                <div className="flex items-center">
                  <div className="text-2xl font-bold">{lead.score}</div>
                  <div className="text-gray-500 text-sm ml-1">/100</div>
                  {lead.llm_confidence && (
                    <div className="ml-2 text-xs text-gray-500">
                      ({lead.llm_confidence}%)
                    </div>
                  )}
                </div>
              </td>
              <td className="px-4 py-4">
                <StatusBadge status={lead.status} />
              </td>
              <td className="px-4 py-4">
                <div className="flex items-center gap-2">
                  {lead.source === 'email' ? (
                    <svg className="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                    </svg>
                  ) : (
                    <svg className="w-4 h-4 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                  )}
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                    lead.source === 'email' ? 'bg-blue-900/30 text-blue-300' : 'bg-green-900/30 text-green-300'
                  }`}>
                    {lead.source === 'email' ? 'Email' : 'Form'}
                  </span>
                </div>
              </td>
              <td className="px-4 py-4 text-sm text-gray-400">
                {formatDate(lead.created_at)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
