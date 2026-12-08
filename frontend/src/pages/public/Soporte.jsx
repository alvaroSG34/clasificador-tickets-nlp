import React, { useState } from 'react'
import { request } from '../../api.js'

function displayMessage(message) {
  if (message.role !== 'assistant') return message.content
  return message.content
    .replace(/(Tu consulta fue registrada\.)\s+(Área asignada:)/, '$1\n$2')
    .replace(/(Área asignada: [^.]+\.)\s+(Tu código de seguimiento es )/, '$1\n$2')
    .replace(/(Tu consulta fue registrada\.)\s+(Tu código de seguimiento es )/, '$1\n$2')
    .replace(/\n(Información ficticia de demostración:)/, '\n\n$1')
}

export default function Soporte() {
  const [chat, setChat] = useState([])
  const [chatInput, setChatInput] = useState('')
  const [chatBusy, setChatBusy] = useState(false)
  const [chatError, setChatError] = useState('')
  const [ticketCode, setTicketCode] = useState(null)

  function reset() {
    setChat([]); setChatInput(''); setChatError(''); setTicketCode(null)
  }

  async function askAgent(event) {
    event.preventDefault()
    const text = chatInput.trim()
    if (!text || chatBusy || ticketCode) return
    const messages = [...chat, { role: 'user', content: text }]
    setChat(messages); setChatInput(''); setChatBusy(true); setChatError('')
    try {
      const result = await request('/public/agent', { method: 'POST', body: { messages } })
      setChat([...messages, { role: 'assistant', content: result.respuesta }])
      setTicketCode(result.codigo_ticket || null)
    } catch (e) {
      setChat(chat); setChatInput(text); setChatError(e.message)
    } finally { setChatBusy(false) }
  }

  return <div className="public-shell">
    <header className="public-header"><a className="brand" href="/soporte"><span className="brand-mark">e<span>.</span></span><span><strong>enlace</strong><small>CENTRO DE AYUDA</small></span></a></header>
    <main className="public-main">
      <div className="public-intro">
        <div className="eyebrow"><span className="eyebrow-dot"/> SOPORTE AL CLIENTE</div>
        <h1>¿En qué podemos<br/><span>ayudarte?</span></h1>
        <p>Cuéntanos tu consulta para que nuestro equipo pueda atenderla.</p>
      </div>
      <section className="public-card" aria-label="Asistente de atención">
        <h2>Asistente de atención</h2>
        <p>Describe tu consulta. Cuando el asistente pueda clasificarla, se registrará automáticamente.</p>
        <p className="muted small">Los mensajes se procesan mediante un servicio externo. No compartas contraseñas ni datos sensibles.</p>
        <div className="chat-messages" aria-live="polite">
          {chat.map((message, index) => <div className={`chat-message chat-message--${message.role}`} key={index}>
            <strong className="chat-message-label">{message.role === 'user' ? 'Tú' : 'Asistente'}</strong>
            <p>{displayMessage(message)}</p>
          </div>)}
          {chatBusy && <p className="chat-status">Procesando tu solicitud…</p>}
        </div>
        {!ticketCode && <form onSubmit={askAgent}>
          <label className="field"><span>Tu mensaje</span><textarea value={chatInput} onChange={e => setChatInput(e.target.value)} maxLength={3000} disabled={chatBusy || chat.length >= 12} /></label>
          <div className="form-actions"><button className="primary-button" disabled={chatBusy || !chatInput.trim() || chat.length >= 12}>Consultar</button></div>
          {chat.length >= 12 && <p className="muted small">Llegaste al límite de mensajes. Inicia una nueva conversación para continuar.</p>}
        </form>}
        {chatError && <div role="alert" className="alert error">{chatError}</div>}
        {chat.length > 0 && <div className="form-actions"><button type="button" onClick={reset} disabled={chatBusy}>Nueva conversación</button></div>}
      </section>
    </main>
    <footer className="public-footer">enlace · Centro de ayuda · <a href="/admin">Acceso del equipo</a></footer>
  </div>
}
