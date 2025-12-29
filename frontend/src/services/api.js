const API_URL = import.meta.env.VITE_API_URL || '/api'

class ApiService {
  async request(endpoint, options = {}) {
    const url = `${API_URL}${endpoint}`
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    }

    try {
      const response = await fetch(url, config)
      
      if (!response.ok) {
        const error = await response.json().catch(() => ({}))
        throw new Error(error.detail || `HTTP ${response.status}`)
      }
      
      return await response.json()
    } catch (error) {
      console.error('API Error:', error)
      throw error
    }
  }

  async createFormLead(data) {
    return this.request('/leads/form', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async getDashboardSummary() {
    return this.request('/dashboard/summary')
  }

  async getLeads(params = {}) {
    // Filter out undefined/null values
    const filteredParams = Object.entries(params).reduce((acc, [key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        acc[key] = value
      }
      return acc
    }, {})
    
    const query = new URLSearchParams(filteredParams).toString()
    return this.request(`/dashboard/leads${query ? `?${query}` : ''}`)
  }

  async getLead(id) {
    return this.request(`/leads/${id}`)
  }

  async searchLeads(query, limit = 20) {
    return this.request(`/dashboard/leads/search?query=${encodeURIComponent(query)}&limit=${limit}`)
  }

  // Gmail Integration
  async getGmailStatus() {
    return this.request('/gmail/status')
  }

  async syncGmail(hoursBack = 24) {
    return this.request(`/gmail/sync?hours_back=${hoursBack}`, {
      method: 'POST'
    })
  }

  async authorizeGmail() {
    window.open('/api/gmail/oauth/authorize', '_blank', 'width=600,height=700')
  }

  // Instagram Integration
  async getInstagramStatus() {
    return this.request('/instagram/status')
  }

  async syncInstagram(hoursBack = 24) {
    return this.request(`/instagram/sync?hours_back=${hoursBack}`, {
      method: 'POST'
    })
  }
}

export default new ApiService()
