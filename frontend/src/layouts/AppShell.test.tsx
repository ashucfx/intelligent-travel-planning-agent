import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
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

  it('exposes mobile navigation state and closes it after selection', async () => {
    const user = userEvent.setup()
    render(<MemoryRouter><AppShell><p>Page content</p></AppShell></MemoryRouter>)
    const toggle = screen.getAllByRole('button', { name: 'Open navigation' })[0]

    expect(toggle).toHaveAttribute('aria-expanded', 'false')
    await user.click(toggle)
    expect(screen.getByRole('button', { name: 'Close navigation' })).toHaveAttribute('aria-expanded', 'true')
    await user.click(screen.getAllByRole('link', { name: 'My trips' })[0])
    expect(screen.getAllByRole('button', { name: 'Open navigation' })[0]).toHaveAttribute('aria-expanded', 'false')
  })
})
