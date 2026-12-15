// S2-8: Thermal image selector with preview and unreadable-image alert
import React, { useState } from 'react'
import { api } from '../api/client'
import { validateImageFile } from '../utils/validators'
import FeedbackBanner from './FeedbackBanner'

export default function ThermalUploader({ reference, onUploaded }) {
  const [file, setFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState('')
  const [error, setError] = useState('')
  const [uploading, setUploading] = useState(false)
  const [uploaded, setUploaded] = useState(false)

  function handleSelect(e) {
    const chosen = e.target.files[0] || null
    setUploaded(false)
    setError('')
    if (previewUrl) URL.revokeObjectURL(previewUrl)
    if (!chosen) {
      setFile(null)
      setPreviewUrl('')
      return
    }
    const problem = validateImageFile(chosen)
    if (problem) {
      setError(problem)
      setFile(null)
      setPreviewUrl('')
      return
    }
    setFile(chosen)
    setPreviewUrl(URL.createObjectURL(chosen))
  }

  async function handleUpload() {
    if (!file) return
    setUploading(true)
    setError('')
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('modality', 'THERMAL')
      const record = await api.post('/api/inspections/' + reference + '/images/', formData, true)
      setUploaded(true)
      if (onUploaded) onUploaded(record)
    } catch (err) {
      setError('Alert: this thermal image could not be uploaded or read. It may be damaged or in a format SolarScan cannot open. Please try again or choose a different thermal image.')
    } finally {
      setUploading(false)
    }
  }

  return (
    <section className="card">
      <h3>Add a thermal image</h3>
      <p className="page-note">Upload the thermal camera image of the same panel. A normal photo cannot be used as a thermal image.</p>
      <input type="file" accept=".jpg,.jpeg,.png" onChange={handleSelect} aria-label="Choose a thermal image" />
      {previewUrl && (
        <div className="preview-box" style={{ marginTop: 12 }}>
          <img src={previewUrl} alt="Preview of the selected thermal panel" />
        </div>
      )}
      <FeedbackBanner type="error" message={error} onClose={() => setError('')} />
      {uploaded && <FeedbackBanner type="success" message="Thermal image uploaded and attached to this inspection." />}
      <div style={{ marginTop: 12, display: 'flex', gap: 10 }}>
        <button type="button" className="btn btn-primary" disabled={!file || uploading} onClick={handleUpload}>
          {uploading ? 'Uploading…' : 'Upload thermal image'}
        </button>
        {error && file && (
          <button type="button" className="btn btn-secondary" onClick={handleUpload}>Retry upload</button>
        )}
      </div>
    </section>
  )
}
