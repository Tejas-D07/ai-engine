export type ChatResult = {
  lead_id: string;
  language: string;
  response: string;
  score: "Hot" | "Warm" | "Cold";
  confidence_metric: number;
  summary: string;
  sentiment: string;
  objections: string[];
  next_action: string;
  ts?: number;
};

export async function createLead(input: {
  name: string;
  phone: string;
  preferred_language?: string;
}): Promise<{ lead_id: string }> {
  const res = await fetch("/api/lead", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
  if (!res.ok) throw new Error(await res.text());
  return await res.json();
}

export async function chatTurn(input: {
  lead_id?: string;
  message: string;
  prior_call_summary?: string;
}): Promise<ChatResult> {
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
  if (!res.ok) throw new Error(await res.text());
  return await res.json();
}

export async function connectRm(input: {
  lead_id: string;
  lead_name?: string;
  lead_phone?: string;
  score?: string;
  summary?: string;
}): Promise<{ rm_name: string; rm_phone?: string; rm_whatsapp_e164?: string; whatsapp_link?: string }> {
  const res = await fetch("/api/connect-rm", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
  if (!res.ok) throw new Error(await res.text());
  return await res.json();
}

