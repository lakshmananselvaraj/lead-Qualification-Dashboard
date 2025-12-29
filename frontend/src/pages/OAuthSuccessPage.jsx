import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import Button from '../components/Button'

export default function OAuthSuccessPage() {
  const navigate = useNavigate()

  useEffect(() => {
    // Auto-redirect after 3 seconds
    const timer = setTimeout(() => {
      navigate('/')
    }, 3000)

    return () => clearTimeout(timer)
  }, [navigate])

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      <div className="max-w-md w-full bg-dark-card border border-dark-border rounded-lg p-8 text-center">
        <div className="mb-6">
          <div className="w-20 h-20 bg-green-500/10 rounded-full flex items-center justify-center mx-auto mb-4">
            <span className="text-5xl">✅</span>
          </div>
          <h1 className="text-2xl font-bold mb-2">Authorization Successful!</h1>
          <p className="text-gray-400">
            Gmail has been successfully connected to your account.
          </p>
        </div>

        <div className="space-y-4">
          <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-4">
            <p className="text-sm text-blue-400">
              🔄 Redirecting to dashboard in 3 seconds...
            </p>
          </div>

          <Button
            onClick={() => navigate('/')}
            className="w-full"
          >
            Go to Dashboard Now
          </Button>
        </div>
      </div>
    </div>
  )
}
