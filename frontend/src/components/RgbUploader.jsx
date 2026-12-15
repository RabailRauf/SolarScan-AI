// S2-6: RGB image selector with preview and retry on failure
import React, { useState } from 'react'
import { api } from '../api/client'
import { validateImageFile } from '../utils/validators'
import FeedbackBanner from './FeedbackBanner'

export default function RgbUploader({ reference, onUploaded }) {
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
      formData.append('modality', 'RGB')
      const record = await api.post('/api/inspections/' + reference + '/images/', formData, true)
      setUploaded(true)
      if (onUploaded) onUploaded(record)
    } catch (err) {
      setError('This image could not be uploaded or read. Please check the file and try again, or choose a different image.')
    } finally {
      setUploading(false)
    }
  }

  return (
    <section className="card">
      <h3>Add an RGB (normal photo) image</h3>
      <input type="file" accept=".jpg,.jpeg,.png" onChange={handleSelect} aria-label="Choose an RGB image" />
      {previewUrl && (
        <div className="preview-box" style={{ marginTop: 12 }}>
          <img src={previewUrl} alt="Preview of the selected RGB panel" />
        </div>
      )}
      <FeedbackBanner type="error" message={error} onClose={() => setError('')} />
      {uploaded && <FeedbackBanner type="success" message="Image uploaded and attached to this inspection." />}
      <div style={{ marginTop: 12, display: 'flex', gap: 10 }}>
        <button type="button" className="btn btn-primary" disabled={!file || uploading} onClick={handleUpload}>
          {uploading ? 'Uploading…' : 'Upload image'}
        </button>
        {error && file && (
          <button type="button" className="btn btn-secondary" onClick={handleUpload}>Retry upload</button>
        )}
      </div>
    </section>
  )
}
