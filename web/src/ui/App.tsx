import React, { useEffect, useMemo, useRef, useState } from "react";
import { chatTurn, connectRm, createLead, type ChatResult } from "./api";
import { getSpeechRecognition, speak } from "./voice";

type Msg = { role: "user" | "ai"; text: string; meta?: React.ReactNode };

function badgeClass(score?: string) {
  if (score === "Hot") return "badge ok";
  if (score === "Warm") return "badge warn";
  if (score === "Cold") return "badge bad";
  return "badge";
}

function waLinkForBroker(brokerDigits: string, leadName: string, leadPhone: string) {
  const digits = brokerDigits.replace(/[^\d]/g, "");
  const text = `Hi, I’m ${leadName}. My number is ${leadPhone}. I’m interested in Rupeezy Partner program. Please connect me to an RM.`;
  return `https://wa.me/${digits}?text=${encodeURIComponent(text)}`;
}

export function App() {
  const [leadName, setLeadName] = useState("");
  const [leadPhone, setLeadPhone] = useState("");
  const [languagePref, setLanguagePref] = useState<"Hindi" | "English" | "Hinglish">("Hinglish");

  const [leadId, setLeadId] = useState<string | null>(null);
  const [chatOpen, setChatOpen] = useState(false);
  const [composer, setComposer] = useState("");
  const [sending, setSending] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [listening, setListening] = useState(false);
  const [lastResult, setLastResult] = useState<ChatResult | null>(null);
  const [rmStatus, setRmStatus] = useState<string | null>(null);

  const brokerWa = useMemo(() => (import.meta as any).env?.VITE_BROKER_WHATSAPP_DIGITS || "919999999999", []);

  const [msgs, setMsgs] = useState<Msg[]>([
    {
      role: "ai",
      text: "Hi! I’m VaniPulse AI for Rupeezy. Tell me what’s stopping you from starting today—joining fee, trust, payout, or support?",
    },
  ]);

  const bodyRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    bodyRef.current?.scrollTo({ top: bodyRef.current.scrollHeight, behavior: "smooth" });
  }, [msgs.length, chatOpen]);

  async function ensureLead() {
    if (leadId) return leadId;
    const name = leadName.trim() || "Lead";
    const phone = leadPhone.trim() || "NA";
    const { lead_id } = await createLead({ name, phone, preferred_language: languagePref });
    setLeadId(lead_id);
    return lead_id;
  }

  async function sendMessage(text: string) {
    const msg = text.trim();
    if (!msg) return;

    setMsgs((m) => [...m, { role: "user", text: msg }]);
    setComposer("");
    setSending(true);
    setRmStatus(null);

    try {
      const id = await ensureLead();
      const result = await chatTurn({ lead_id: id, message: msg });
      setLastResult(result);

      const meta = (
        <div className="meta">
          <span className={badgeClass(result.score)}>{result.score}</span>
          <span className="badge">{result.language}</span>
          <span className="badge">{result.sentiment}</span>
          <span className="badge">{result.next_action}</span>
        </div>
      );

      setMsgs((m) => [...m, { role: "ai", text: result.response, meta }]);
      if (voiceEnabled) speak(result.response);
    } catch (e: any) {
      setMsgs((m) => [
        ...m,
        { role: "ai", text: "Sorry — I couldn’t process that. Please try again.", meta: <div className="meta">{String(e?.message || e)}</div> },
      ]);
    } finally {
      setSending(false);
    }
  }

  async function handoffToRm() {
    setRmStatus("Connecting you to an RM…");
    try {
      const id = await ensureLead();
      const res = await connectRm({
        lead_id: id,
        lead_name: leadName.trim() || undefined,
        lead_phone: leadPhone.trim() || undefined,
        score: lastResult?.score,
        summary: lastResult?.summary,
      });
      if (res.whatsapp_link) {
        setRmStatus(`Assigned: ${res.rm_name}. Opening WhatsApp…`);
        window.open(res.whatsapp_link, "_blank", "noopener,noreferrer");
      } else {
        setRmStatus(`Assigned: ${res.rm_name}. (WhatsApp link not configured)`);
      }
    } catch (e: any) {
      setRmStatus(String(e?.message || e));
    }
  }

  function startVoice() {
    const Rec = getSpeechRecognition();
    if (!Rec) {
      setMsgs((m) => [...m, { role: "ai", text: "Voice input isn’t supported on this browser. Please type instead." }]);
      return;
    }
    const r = new (Rec as any)();
    r.lang = languagePref === "Hindi" ? "hi-IN" : "en-IN";
    r.interimResults = true;
    r.continuous = false;

    let finalText = "";
    setListening(true);

    r.onresult = (ev: SpeechRecognitionEvent) => {
      let interim = "";
      for (let i = ev.resultIndex; i < ev.results.length; i++) {
        const chunk = ev.results[i][0]?.transcript || "";
        if (ev.results[i].isFinal) finalText += chunk;
        else interim += chunk;
      }
      setComposer((finalText + " " + interim).trim());
    };
    r.onerror = () => {
      setListening(false);
    };
    r.onend = () => {
      setListening(false);
      const toSend = (finalText || composer).trim();
      if (toSend) void sendMessage(toSend);
    };
    r.start();
  }

  const whatsappToBrokerHref = useMemo(() => {
    if (!leadName.trim() || !leadPhone.trim()) return null;
    return waLinkForBroker(brokerWa, leadName.trim(), leadPhone.trim());
  }, [brokerWa, leadName, leadPhone]);

  return (
    <>
      <div className="topbar">
        <div className="container topbar-inner">
          <a className="brand" href="#top">
            <div className="logo" />
            <div className="brand-text">
              <strong>VaniPulse AI</strong>
              <span>Rupeezy — multilingual outreach + RM bridge</span>
            </div>
          </a>
          <div className="nav">
            <a className="btn small" href="#demo">
              Live Demo
            </a>
            <a className="btn small" href="#handoff">
              RM Handoff
            </a>
            <button className="btn small primary" onClick={() => setChatOpen(true)}>
              Open Chat
            </button>
          </div>
        </div>
      </div>

      <main id="top">
        <div className="container hero">
          <div className="hero-grid">
            <div>
              <h1 className="headline">Close the “18% conversion gap” with autonomous voice + chat.</h1>
              <p className="subhead">
                VaniPulse AI is Rupeezy’s privacy-first local AI brain for instant, multilingual outreach (Hindi/English/Hinglish). It handles
                objections 24/7, scores lead quality, and bridges leads to a human RM at the perfect moment—doubling efficiency and national reach.
              </p>
              <div className="row">
                <button className="btn primary" onClick={() => setChatOpen(true)}>
                  Talk to VaniPulse
                </button>
                <a className="btn" href="#handoff">
                  Connect to RM
                </a>
                <a className="btn" href="#whatsapp">
                  WhatsApp to Broker
                </a>
              </div>
              <div className="pill-row">
                <div className="pill">Zero joining fee</div>
                <div className="pill">100% brokerage sharing</div>
                <div className="pill">Daily payouts</div>
                <div className="pill">SEBI-compliant scripting</div>
              </div>
            </div>

            <div className="card">
              <h3>Lead capture (real-world)</h3>
              <p>Enter details once. Chat + RM handoff will use this context. WhatsApp button forwards your number to the broker instantly.</p>
              <div style={{ height: 12 }} />

              <div className="field">
                <label>Your name</label>
                <input value={leadName} onChange={(e) => setLeadName(e.target.value)} placeholder="e.g. Ankit Sharma" />
              </div>
              <div className="field">
                <label>Mobile number</label>
                <input value={leadPhone} onChange={(e) => setLeadPhone(e.target.value)} placeholder="e.g. +91 98xxxxxxx" inputMode="tel" />
              </div>
              <div className="field">
                <label>Language preference</label>
                <select value={languagePref} onChange={(e) => setLanguagePref(e.target.value as any)}>
                  <option value="Hinglish">Hinglish</option>
                  <option value="Hindi">Hindi</option>
                  <option value="English">English</option>
                </select>
              </div>

              <div className="row">
                <button className="btn primary" onClick={() => setChatOpen(true)}>
                  Start conversation
                </button>
                <button
                  className="btn"
                  onClick={() => {
                    setLeadId(null);
                    setMsgs([
                      {
                        role: "ai",
                        text: "Hi! I’m VaniPulse AI for Rupeezy. Tell me what’s stopping you from starting today—joining fee, trust, payout, or support?",
                      },
                    ]);
                    setLastResult(null);
                  }}
                >
                  Reset
                </button>
              </div>
              <div style={{ height: 10 }} />
              <div className="muted">
                Tip: On mobile, tap “Open Chat” then the mic button for voice input. For best accuracy, speak naturally and pause briefly at the end.
              </div>
            </div>
          </div>

          <div className="section">
            <h2 className="section-title" id="demo">
              What VaniPulse does
            </h2>
            <div className="grid-3">
              <div className="card">
                <h3>24/7 objection handling</h3>
                <p>Handles “trust”, “busy”, “already have broker”, “no contacts” and more with persuasive, sponsor-safe rebuttals.</p>
              </div>
              <div className="card">
                <h3>Lead scoring</h3>
                <p>Automatically categorizes leads as Hot/Warm/Cold using sentiment trend + objection severity + engagement depth.</p>
              </div>
              <div className="card">
                <h3>RM bridge</h3>
                <p>For Hot leads, triggers immediate human handoff with a structured summary so RMs close faster.</p>
              </div>
            </div>
          </div>

          <div className="section" id="handoff">
            <h2 className="section-title">Connect to RM (handoff)</h2>
            <div className="two-col">
              <div className="card">
                <h3>One-click RM handoff</h3>
                <p>
                  When you click, the system assigns an RM and opens WhatsApp with the full lead context. To make this work in production, set{" "}
                  <code>RM_DIRECTORY_JSON</code> on the backend.
                </p>
                <div style={{ height: 12 }} />
                <div className="row">
                  <button className="btn primary" onClick={() => void handoffToRm()}>
                    Connect to RM now
                  </button>
                  <button className="btn" onClick={() => setVoiceEnabled((v) => !v)}>
                    Voice output: {voiceEnabled ? "On" : "Off"}
                  </button>
                </div>
                <div style={{ height: 10 }} />
                {rmStatus ? <div className="muted">{rmStatus}</div> : <div className="muted">Best practice: capture the lead’s name + phone first.</div>}
              </div>

              <div className="card" id="whatsapp">
                <h3>WhatsApp to Broker (instant)</h3>
                <p>
                  This immediately opens WhatsApp to the broker’s number with a prefilled message containing the lead’s number. This is the only
                  reliable way on the web to “direct the client’s number to the broker immediately” (the lead must consent by clicking Send).
                </p>
                <div style={{ height: 12 }} />
                <div className="row">
                  <a className={`btn primary ${!whatsappToBrokerHref ? "disabled" : ""}`} href={whatsappToBrokerHref || "#"} target="_blank" rel="noreferrer">
                    WhatsApp broker now
                  </a>
                </div>
                <div style={{ height: 10 }} />
                <div className="muted">
                  Configure broker number using <code>VITE_BROKER_WHATSAPP_DIGITS</code> (digits only, e.g. <code>9198XXXXXXXX</code>).
                </div>
              </div>
            </div>
          </div>

          <div className="section">
            <h2 className="section-title">Privacy-first & compliant</h2>
            <div className="card">
              <h3>Local brain + sponsor-safe knowledge</h3>
              <p>
                The backend uses a local rules + RAG-style knowledge store and avoids guaranteeing returns. It’s designed to hand off to humans
                before any sensitive edge cases.
              </p>
            </div>
          </div>

          <div className="section" style={{ paddingBottom: 90 }}>
            <div className="muted">
              © {new Date().getFullYear()} VaniPulse AI for Rupeezy. Built for production deployment (single backend serving the built frontend).
            </div>
          </div>
        </div>
      </main>

      {!chatOpen ? (
        <div className="toggle">
          <button className="btn primary" onClick={() => setChatOpen(true)}>
            Chat / Voice
          </button>
        </div>
      ) : (
        <div className="chat-shell" aria-live="polite">
          <div className="chat">
            <div className="chat-header">
              <div className="chat-title">
                <strong>VaniPulse Chat</strong>
                <span>{leadId ? `Session: ${leadId}` : "Not started yet"}</span>
              </div>
              <div className="row">
                <button className="btn small" onClick={() => setChatOpen(false)}>
                  Close
                </button>
              </div>
            </div>

            <div className="chat-body" ref={bodyRef}>
              {msgs.map((m, idx) => (
                <div key={idx} className={`bubble ${m.role === "user" ? "user" : "ai"}`}>
                  {m.text}
                  {m.meta}
                </div>
              ))}
            </div>

            <div className="chat-footer">
              <div className="composer">
                <input
                  value={composer}
                  onChange={(e) => setComposer(e.target.value)}
                  placeholder={sending ? "Thinking…" : "Type your message (or use mic)…"}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") void sendMessage(composer);
                  }}
                  disabled={sending}
                />
                <button className="btn small" onClick={() => startVoice()} disabled={sending || listening}>
                  {listening ? "Listening…" : "Mic"}
                </button>
                <button className="btn small primary" onClick={() => void sendMessage(composer)} disabled={sending}>
                  Send
                </button>
              </div>

              <div className="row">
                <button className="btn small" onClick={() => setVoiceEnabled((v) => !v)}>
                  Voice: {voiceEnabled ? "On" : "Off"}
                </button>
                <button className="btn small" onClick={() => void handoffToRm()}>
                  RM Handoff
                </button>
                {whatsappToBrokerHref ? (
                  <a className="btn small" href={whatsappToBrokerHref} target="_blank" rel="noreferrer">
                    WhatsApp Broker
                  </a>
                ) : (
                  <span className="muted">Add name + phone to enable WhatsApp broker.</span>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

