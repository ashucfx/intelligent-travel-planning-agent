import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'
import { AppShell } from './AppShell'

describe('Shell', () => {
  it('renders accessible navigation and product footer', () => {
    render(<MemoryRouter><AppShell><p>Page content</p></AppShell></MemoryRouter>)
    expect(screen.getByRole('link', { name: 'Waypoint home' })).toBeInTheDocument()
    expect(screen.getByRole('navigation', { name: 'Main navigation' })).toBeInTheDocument()
    expect(screen.getByText('Planning only · No bookings')).toBeInTheDocument()
  })
})
