// S1-5: App shell with navigation and the route skeleton for all sprints
import React from 'react'
import { Routes, Route, Link, Navigate, useNavigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import Register from './pages/Register'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import NewInspection from './pages/NewInspection'
import Results from './pages/Results'
import History from './pages/History'
import InspectionDetail from './pages/InspectionDetail'
import Plans from './pages/Plans'
import Compare from './pages/Compare'
import TechnicianStatus from './pages/TechnicianStatus'
import VerificationQueue from './pages/admin/VerificationQueue'
import AdminAccounts from './pages/admin/AdminAccounts'
import AdminRecords from './pages/admin/AdminRecords'
import AdminPlans from './pages/admin/AdminPlans'
import ChatbotWidget from './components/ChatbotWidget'

function HomePage() {
  return (
    <main className="container">
      <section className="hero">
        <h1>SolarScan</h1>
        <p>Upload photos of your solar panels and get an AI-based health estimate, findings and care recommendations.</p>
        <Link className="btn btn-primary" to="/register">Get started</Link>
      </section>
      <section className="light-section">
        <h2>How it works</h2>
        <p>Create an inspection, add RGB or thermal images, and SolarScan checks them for dust, bird droppings, cracks, electrical damage and hotspots.</p>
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
            <Link to="/inspections/new">New inspection</Link>
            <Link to="/history">History</Link>
            <Link to="/plans">Plans</Link>
            <Link to="/compare">Compare</Link>
            {user.role === 'TECHNICIAN' && <Link to="/technician/status">My verification</Link>}
            {user.role === 'ADMIN' && <Link to="/admin/verifications">Admin</Link>}
            <button type="button" className="btn btn-secondary" onClick={handleLogout}>Log out</button>
          </>
        ) : (
          <>
            <Link to="/plans">Plans</Link>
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
        <Route path="/plans" element={<Plans />} />
        <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
        <Route path="/inspections/new" element={<ProtectedRoute><NewInspection /></ProtectedRoute>} />
        <Route path="/inspections/:reference/results" element={<ProtectedRoute><Results /></ProtectedRoute>} />
        <Route path="/inspections/:reference" element={<ProtectedRoute><InspectionDetail /></ProtectedRoute>} />
        <Route path="/history" element={<ProtectedRoute><History /></ProtectedRoute>} />
        <Route path="/compare" element={<ProtectedRoute><Compare /></ProtectedRoute>} />
        <Route path="/technician/status" element={<ProtectedRoute><TechnicianStatus /></ProtectedRoute>} />
        <Route path="/admin/verifications" element={<ProtectedRoute adminOnly><VerificationQueue /></ProtectedRoute>} />
        <Route path="/admin/accounts" element={<ProtectedRoute adminOnly><AdminAccounts /></ProtectedRoute>} />
        <Route path="/admin/records" element={<ProtectedRoute adminOnly><AdminRecords /></ProtectedRoute>} />
        <Route path="/admin/plans" element={<ProtectedRoute adminOnly><AdminPlans /></ProtectedRoute>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      <ChatbotWidget />
    </AuthProvider>
  )
}
