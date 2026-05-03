from typing import List, Dict

class ConversationMemory:
    def __init__(self):
        self.history: List[Dict[str, str]] = []
        self.objection_history: List[Dict] = []
        self.sentiment_progression: List[str] = []
        
    def add_interaction(self, role: str, content: str):
        self.history.append({"role": role, "content": content})
        
    def add_objection(self, objection_type: str, severity: float):
        """Tracks detailed objection metadata for advanced lead scoring."""
        self.objection_history.append({
            "type": objection_type, 
            "severity": severity
        })
        
    def add_sentiment(self, sentiment: str):
        self.sentiment_progression.append(sentiment)
        
    def get_context_string(self, max_turns: int = 4) -> str:
        """
        Optimized context injection to reduce prompt latency and token usage.
        Only feeds the last N turns.
        """
        recent = self.history[-max_turns*2:] if len(self.history) > max_turns*2 else self.history
        return "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in recent])

    def get_memory_summary(self) -> dict:
        """Returns intelligence snapshot for prompt orchestration."""
        return {
            "history_length": len(self.history) // 2,
            "objection_history": self.objection_history,
            "sentiment_progression": self.sentiment_progression,
            "current_sentiment": self.sentiment_progression[-1] if self.sentiment_progression else "Neutral"
        }
