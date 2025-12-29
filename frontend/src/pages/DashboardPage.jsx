import { useState } from 'react'
import { useApi } from '../hooks/useApi'
import api from '../services/api'
import SummaryCard from '../components/SummaryCard'
import LeadsTable from '../components/LeadsTable'
import LeadDetailModal from '../components/LeadDetailModal'
import LoadingSkeleton from '../components/LoadingSkeleton'
import ErrorState from '../components/ErrorState'
import GmailSync from '../components/GmailSync'
import InstagramSync from '../components/InstagramSync'

export default function DashboardPage() {
  const [selectedLead, setSelectedLead] = useState(null)
  const [statusFilter, setStatusFilter] = useState('')

  const { data: summary, loading: summaryLoading, error: summaryError } = useApi(
    () => api.getDashboardSummary(),
    []
  )

  const { data: leads, loading: leadsLoading, error: leadsError, refetch } = useApi(
    () => api.getLeads({ status: statusFilter || undefined }),
    [statusFilter]
  )

  const handleLeadClick = (lead) => {
    setSelectedLead(lead)
  }

  const handleCloseModal = () => {
    setSelectedLead(null)
  }

  const handleSyncComplete = () => {
    // Refresh dashboard data after sync
    refetch()
  }

  if (summaryError || leadsError) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <ErrorState message={summaryError || leadsError} />
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Lead Dashboard</h1>
        <p className="text-gray-400">
          Track and manage your construction leads
        </p>
      </div>

      {summaryLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {[...Array(4)].map((_, i) => (
            <LoadingSkeleton key={i} className="h-32" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <SummaryCard
            title="Total Leads"
            value={summary?.total_leads || 0}
            icon="📊"
            bgColor="bg-blue-500/10"
            textColor="text-blue-400"
          />
          <SummaryCard
            title="Hot Leads"
            value={summary?.hot_leads || 0}
            icon="🔥"
            bgColor="bg-red-500/10"
            textColor="text-red-400"
          />
          <SummaryCard
            title="Warm Leads"
            value={summary?.warm_leads || 0}
            icon="⚡"
            bgColor="bg-orange-500/10"
            textColor="text-orange-400"
          />
          <SummaryCard
            title="Cold Leads"
            value={summary?.cold_leads || 0}
            icon="❄️"
            bgColor="bg-cyan-500/10"
            textColor="text-cyan-400"
          />
        </div>
      )}

      {/* Integration Controls */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <GmailSync onSyncComplete={handleSyncComplete} />
        <InstagramSync onSyncComplete={handleSyncComplete} />
      </div>

      <div className="bg-dark-card border border-dark-border rounded-lg p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold">All Leads</h2>
          <div className="flex items-center space-x-4">
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="px-4 py-2 bg-dark-bg border border-dark-border rounded-lg focus:ring-2 focus:ring-blue-500 outline-none"
            >
              <option value="">All Status</option>
              <option value="hot">Hot</option>
              <option value="warm">Warm</option>
              <option value="cold">Cold</option>
            </select>
          </div>
        </div>

        {leadsLoading ? (
          <div className="space-y-4">
            {[...Array(5)].map((_, i) => (
              <LoadingSkeleton key={i} className="h-16" />
            ))}
          </div>
        ) : (
          <LeadsTable leads={leads || []} onLeadClick={handleLeadClick} />
        )}
      </div>

      {selectedLead && (
        <LeadDetailModal lead={selectedLead} onClose={handleCloseModal} />
      )}
    </div>
  )
}
