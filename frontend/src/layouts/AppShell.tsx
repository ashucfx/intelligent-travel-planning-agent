import { useState } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { Compass, Menu, Plane, Plus, X } from 'lucide-react'
import { API_BASE_URL } from '../services/apiClient'

export function AppShell({ children }: { children: React.ReactNode }) {
  const [menuOpen, setMenuOpen] = useState(false)
  return <div className="app-shell">
    <header className="topbar">
      <Link className="brand" to="/" aria-label="Waypoint home">
        <span className="brand-mark"><Compass size={19} strokeWidth={2.2} /></span>
        <span>waypoint<span className="brand-dot">.</span></span>
      </Link>
      <button className="mobile-menu" type="button" aria-label={menuOpen ? 'Close navigation' : 'Open navigation'} aria-expanded={menuOpen} aria-controls="primary-navigation" onClick={() => setMenuOpen(!menuOpen)}>
        {menuOpen ? <X size={20} /> : <Menu size={20} />}
      </button>
      <nav id="primary-navigation" className={menuOpen ? 'nav-links nav-open' : 'nav-links'} aria-label="Main navigation">
        <NavLink to="/" onClick={() => setMenuOpen(false)}>Overview</NavLink>
        <NavLink to="/history" onClick={() => setMenuOpen(false)}>My trips</NavLink>
        <a href={`${API_BASE_URL}/docs`} target="_blank" rel="noreferrer">How it works</a>
        <Link className="button button-primary nav-cta" to="/plan" onClick={() => setMenuOpen(false)}><Plus size={16} /> Plan a trip</Link>
      </nav>
    </header>
    <main>{children}</main>
    <footer className="footer"><div className="footer-brand"><Plane size={15} /> waypoint</div><span>Thoughtful plans, grounded in research.</span><span>Planning only · No bookings</span></footer>
  </div>
}
