type SpeechRecognitionLike = typeof window extends any
  ? (new (...args: any[]) => SpeechRecognition) & { prototype: SpeechRecognition }
  : never;

export function getSpeechRecognition(): SpeechRecognitionLike | null {
  const w = window as any;
  return (w.SpeechRecognition || w.webkitSpeechRecognition) ?? null;
}

export function speak(text: string) {
  try {
    const u = new SpeechSynthesisUtterance(text);
    u.rate = 1.02;
    u.pitch = 1.0;
    u.volume = 1.0;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  } catch {
    // ignore
  }
}

