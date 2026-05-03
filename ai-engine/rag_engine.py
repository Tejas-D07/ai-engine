class RAGEngine:
    def __init__(self):
        # Simulated vector database/knowledge store (FAISS/Chroma alternative for MVP)
        # Contains sponsor-approved FAQs and Appendix A script rules.
        self.knowledge_base = {
            "joining_fee": "Rupeezy AP Partner program has absolutely ZERO joining fee.",
            "brokerage": "Rupeezy offers up to 100% brokerage sharing for its partners, the highest in the industry.",
            "payout": "Payouts for APs are processed daily, directly credited to your linked bank account.",
            "support": "Rupeezy provides end-to-end backoffice, marketing material, and client support so partners can focus entirely on acquisition.",
            "compliance": "Compliance mandate (Appendix A): Partners must not guarantee returns. Always state that investments are subject to market risks.",
            "eligibility": "Anyone with an active NISM certification and basic KYC documents can become a Rupeezy Authorized Person."
        }
        
    def retrieve_context(self, query: str) -> str:
        """
        Simulates retrieving relevant documents based on semantic similarity.
        Grounds AI responses in factual, sponsor-safe knowledge.
        """
        query = query.lower()
        retrieved = []
        
        if any(kw in query for kw in ["fee", "cost", "join", "pay", "charge"]):
            retrieved.append(self.knowledge_base["joining_fee"])
            
        if any(kw in query for kw in ["brokerage", "share", "percentage", "commission", "earning"]):
            retrieved.append(self.knowledge_base["brokerage"])
            
        if any(kw in query for kw in ["payout", "money", "when", "daily", "account"]):
            retrieved.append(self.knowledge_base["payout"])
            
        if any(kw in query for kw in ["guarantee", "risk", "surety", "compliance"]):
            retrieved.append(self.knowledge_base["compliance"])
            
        if any(kw in query for kw in ["eligible", "who can", "nism", "documents"]):
            retrieved.append(self.knowledge_base["eligibility"])
            
        if not retrieved:
            # Default fallback context for general queries
            return "Rupeezy AP program offers: 0 joining fee, 100% brokerage sharing, and daily payouts."
            
        # Join retrieved documents to form the grounded context
        return " | ".join(retrieved)
