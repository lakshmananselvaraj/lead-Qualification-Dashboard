import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'
import FormInput from '../components/FormInput'
import FormSelect from '../components/FormSelect'
import Button from '../components/Button'
import Alert from '../components/Alert'

export default function LeadCapturePage() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(false)

  const [formData, setFormData] = useState({
    name: '',
    email: '',
    company: '',
    role: '',
    company_type: '',
    project_size: '',
    active_projects: '',
    timeline: '',
    message: ''
  })

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({ ...prev, [name]: value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setSuccess(false)

    try {
      const payload = {
        ...formData,
        active_projects: formData.active_projects ? parseInt(formData.active_projects) : null
      }
      
      await api.createFormLead(payload)
      setSuccess(true)
      
      setTimeout(() => {
        navigate('/')
      }, 2000)
    } catch (err) {
      setError(err.message || 'Failed to submit lead')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <div className="bg-dark-card border border-dark-border rounded-lg p-8">
        <h2 className="text-3xl font-bold mb-2">Submit Lead Information</h2>
        <p className="text-gray-400 mb-8">
          Fill out the form below to qualify a new construction lead
        </p>

        {error && (
          <Alert type="error" message={error} onClose={() => setError(null)} />
        )}

        {success && (
          <Alert type="success" message="Lead submitted successfully! Redirecting..." />
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <FormInput
              label="Contact Name"
              name="name"
              value={formData.name}
              onChange={handleChange}
              required
              placeholder="John Doe"
            />

            <FormInput
              label="Email"
              name="email"
              type="email"
              value={formData.email}
              onChange={handleChange}
              required
              placeholder="john@company.com"
            />

            <FormInput
              label="Company Name"
              name="company"
              value={formData.company}
              onChange={handleChange}
              placeholder="ABC Construction"
            />

            <FormInput
              label="Role / Title"
              name="role"
              value={formData.role}
              onChange={handleChange}
              placeholder="Project Manager"
            />

            <FormSelect
              label="Company Type"
              name="company_type"
              value={formData.company_type}
              onChange={handleChange}
              options={[
                { value: '', label: 'Select type' },
                { value: 'general_contractor', label: 'General Contractor' },
                { value: 'builder', label: 'Builder' },
                { value: 'infrastructure', label: 'Infrastructure' },
                { value: 'residential', label: 'Residential' },
                { value: 'commercial', label: 'Commercial' }
              ]}
            />

            <FormSelect
              label="Project Size"
              name="project_size"
              value={formData.project_size}
              onChange={handleChange}
              options={[
                { value: '', label: 'Select size' },
                { value: 'small', label: 'Small' },
                { value: 'medium', label: 'Medium' },
                { value: 'large', label: 'Large' },
                { value: 'enterprise', label: 'Enterprise' }
              ]}
            />

            <FormInput
              label="Active Projects"
              name="active_projects"
              type="number"
              value={formData.active_projects}
              onChange={handleChange}
              placeholder="5"
              min="0"
            />

            <FormSelect
              label="Timeline"
              name="timeline"
              value={formData.timeline}
              onChange={handleChange}
              options={[
                { value: '', label: 'Select timeline' },
                { value: 'immediate', label: 'Immediate' },
                { value: 'this_month', label: 'This Month' },
                { value: 'this_quarter', label: 'This Quarter' },
                { value: 'next_quarter', label: 'Next Quarter' },
                { value: 'next_year', label: 'Next Year' },
                { value: 'exploring', label: 'Just Exploring' }
              ]}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Message
            </label>
            <textarea
              name="message"
              value={formData.message}
              onChange={handleChange}
              rows={4}
              className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all"
              placeholder="Tell us about your project..."
            />
          </div>

          <div className="flex items-center justify-end space-x-4">
            <Button
              type="button"
              variant="secondary"
              onClick={() => navigate('/')}
              disabled={loading}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={loading}>
              {loading ? 'Submitting...' : 'Submit Lead'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  )
}
