
import React from 'react'
import { Routes, Route, Link, Navigate, useNavigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import Register from './pages/Register'
import Login from './pages/Login'

function HomePage() {
  return (
    <main className="container">
      <section className="hero">
        <h1>SolarScan</h1>
        <p>
          Upload photos of your solar panels and get an AI-based
          health estimate, findings and care recommendations.
        </p>
        <Link className="btn btn-primary" to="/register">
          Get started
        </Link>
      </section>

      <section className="light-section">
        <h2>How it works</h2>
        <p>
          SolarScan helps inspect solar panels for dust, bird
          droppings, cracks, physical damage and hotspots.
        </p>
      </section>
    </main>
  )
}

function NavBar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  async function handleLogout() {
    await logout()
    navigate('/login')
  }

  return (
    <header className="nav">
      <Link className="brand" to="/">SolarScan</Link>

      <nav>
        {user ? (
          <>
            <Link to="/dashboard">Dashboard</Link>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleLogout}
            >
              Log out
            </button>
          </>
        ) : (
          <>
            <Link to="/login">Log in</Link>
            <Link to="/register">Register</Link>
          </>
        )}
      </nav>
    </header>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <NavBar />

      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/register" element={<Register />} />
        <Route path="/login" element={<Login />} />

        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <main className="container">
                <h1>Dashboard</h1>
                <p>SolarScan dashboard is under development.</p>
              </main>
            </ProtectedRoute>
          }
        />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AuthProvider>
  )
}
