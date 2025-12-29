import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import LeadCapturePage from './pages/LeadCapturePage'
import DashboardPage from './pages/DashboardPage'
import OAuthSuccessPage from './pages/OAuthSuccessPage'

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-dark-bg text-white">
        <nav className="bg-dark-card border-b border-dark-border">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex items-center justify-between h-16">
              <div className="flex items-center space-x-8">
                <h1 className="text-xl font-bold">Lead Qualification</h1>
                <div className="flex space-x-4">
                  <Link
                    to="/"
                    className="px-3 py-2 rounded-md text-sm font-medium hover:bg-dark-hover transition-colors"
                  >
                    Dashboard
                  </Link>
                  <Link
                    to="/capture"
                    className="px-3 py-2 rounded-md text-sm font-medium hover:bg-dark-hover transition-colors"
                  >
                    New Lead
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </nav>
        <main>
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/capture" element={<LeadCapturePage />} />
            <Route path="/oauth/success" element={<OAuthSuccessPage />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
