// S2-5: Data-use notice and consent, analysis stays blocked until agreed
import React, { useState } from 'react'
import { api } from '../api/client'
import FeedbackBanner from './FeedbackBanner'

export default function ConsentNotice({ reference, onAgreed }) {
  const [checked, setChecked] = useState(false)
  const [agreed, setAgreed] = useState(false)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  async function handleAgree() {
    setSaving(true)
    setError('')
    try {
      await api.post('/api/inspections/' + reference + '/consent/', { agreed: true })
      setAgreed(true)
      if (onAgreed) onAgreed()
    } catch (e) {
      setError('We could not save your consent. Please try again.')
    } finally {
      setSaving(false)
    }
  }

  if (agreed) {
    return <FeedbackBanner type="success" message="Thank you. Your consent has been saved and you can continue." />
  }

  return (
    <section className="card">
      <h3>How your images will be used</h3>
      <p>
        Your panel images will be checked by SolarScan's AI models to look for dust, bird droppings,
        cracks, electrical damage and hotspots. The results are estimates to help you plan maintenance.
        Your images are stored with your inspection and are only visible to you and SolarScan administrators.
      </p>
      <FeedbackBanner type="error" message={error} onClose={() => setError('')} />
      <label>
        <input type="checkbox" checked={checked} onChange={(e) => setChecked(e.target.checked)} />{' '}
        I understand and agree to my images being analysed as described above.
      </label>
      <div style={{ marginTop: 12 }}>
        <button type="button" className="btn btn-primary" disabled={!checked || saving} onClick={handleAgree}>
          {saving ? 'Saving…' : 'Agree and continue'}
        </button>
      </div>
    </section>
  )
}
