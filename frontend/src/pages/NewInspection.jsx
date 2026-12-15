// S2-3: New Inspection page with pathway selector, consent, uploads and analyse
import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api/client'
import ConsentNotice from '../components/ConsentNotice'
import RgbUploader from '../components/RgbUploader'
import ThermalUploader from '../components/ThermalUploader'
import UploadSummary from '../components/UploadSummary'
import FeedbackBanner from '../components/FeedbackBanner'

const PATHWAYS = [
  { value: 'RGB', label: 'RGB only', text: 'Normal photos of the panels.' },
  { value: 'THERMAL', label: 'Thermal only', text: 'Thermal camera images of the panels.' },
  { value: 'BOTH', label: 'Both', text: 'RGB photos and thermal images together.' },
]

export default function NewInspection() {
  const navigate = useNavigate()
  const [pathway, setPathway] = useState('RGB')
  const [inspection, setInspection] = useState(null)
  const [consented, setConsented] = useState(false)
  const [images, setImages] = useState([])
  const [error, setError] = useState('')
  const [creating, setCreating] = useState(false)
  const [analysing, setAnalysing] = useState(false)

  async function handleCreate() {
    setCreating(true)
    setError('')
    try {
      const created = await api.post('/api/inspections/', { pathway })
      setInspection(created)
    } catch (e) {
      setError('We could not start a new inspection. Please try again.')
    } finally {
      setCreating(false)
    }
  }

  function handleUploaded(record) {
    setImages((prev) => [...prev, record])
  }

  async function handleAnalyse() {
    setAnalysing(true)
    setError('')
    try {
      await api.post('/api/inspections/' + inspection.reference + '/analyze/')
      navigate('/inspections/' + inspection.reference + '/results')
    } catch (e) {
      setError('Analysis could not be started. Please make sure you have agreed to the data-use notice and added at least one image.')
      setAnalysing(false)
    }
  }

  return (
    <main className="container">
      <h1>New inspection</h1>
      <FeedbackBanner type="error" message={error} onClose={() => setError('')} />
      {!inspection && (
        <section className="card">
          <h3>Choose what you want to check</h3>
          <div className="pathway-options">
            {PATHWAYS.map((option) => (
              <label key={option.value} className={'pathway-option' + (pathway === option.value ? ' selected' : '')}>
                <input
                  type="radio"
                  name="pathway"
                  value={option.value}
                  checked={pathway === option.value}
                  onChange={() => setPathway(option.value)}
                />{' '}
                <strong>{option.label}</strong>
                <br />
                <span className="page-note">{option.text}</span>
              </label>
            ))}
          </div>
          <button type="button" className="btn btn-primary" disabled={creating} onClick={handleCreate}>
            {creating ? 'Starting…' : 'Start inspection'}
          </button>
        </section>
      )}
      {inspection && (
        <>
          <p>Inspection reference: <strong>{inspection.reference}</strong></p>
          <ConsentNotice reference={inspection.reference} onAgreed={() => setConsented(true)} />
          {consented && (
            <>
              {(pathway === 'RGB' || pathway === 'BOTH') && (
                <RgbUploader reference={inspection.reference} onUploaded={handleUploaded} />
              )}
              {(pathway === 'THERMAL' || pathway === 'BOTH') && (
                <ThermalUploader reference={inspection.reference} onUploaded={handleUploaded} />
              )}
              <UploadSummary images={images} />
              <button type="button" className="btn btn-primary" disabled={images.length === 0 || analysing} onClick={handleAnalyse}>
                {analysing ? 'Analysing…' : 'Analyse my images'}
              </button>
            </>
          )}
        </>
      )}
    </main>
  )
}
