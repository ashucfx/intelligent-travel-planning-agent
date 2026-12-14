import { Component, type ErrorInfo, type ReactNode } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from './layouts/AppShell'
import { Alert } from './components/Ui'
import { CreateTrip } from './pages/CreateTrip'
import { EmailDelivery } from './pages/EmailDelivery'
import { Home } from './pages/Home'
import { ItineraryPage } from './pages/ItineraryPage'
import { TripHistory } from './pages/TripHistory'
import { TripProgress } from './pages/TripProgress'

class AppErrorBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  componentDidCatch(error: Error, info: ErrorInfo) { console.error('Application rendering error', error.name, info.componentStack) }
  render() {
    if (this.state.failed) return <div className="page-wrap boundary-error"><Alert>The page encountered an unexpected problem. Refresh to try again.</Alert><button className="button button-secondary" onClick={() => window.location.reload()}>Refresh page</button></div>
    return this.props.children
  }
}

export function App() {
  return <AppErrorBoundary><AppShell><Routes>
    <Route path="/" element={<Home />} />
    <Route path="/plan" element={<CreateTrip />} />
    <Route path="/history" element={<TripHistory />} />
    <Route path="/trips/:tripId/progress" element={<TripProgress />} />
    <Route path="/trips/:tripId/itinerary" element={<ItineraryPage />} />
    <Route path="/trips/:tripId/email" element={<EmailDelivery />} />
    <Route path="*" element={<Navigate to="/" replace />} />
  </Routes></AppShell></AppErrorBoundary>
}
