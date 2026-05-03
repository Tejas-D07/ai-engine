class ObjectionHandler:
    def __init__(self):
        # Upgraded with severity scoring and highly persuasive, sponsor-focused CTAs
        self.objections = {
            "already_have_broker": {
                "keywords": ["already have", "another broker", "other broker", "zerodha", "groww", "upstox", "pehle se"],
                "severity": 0.6,
                "rebuttal": "I completely understand! Many of our top Rupeezy partners started with other brokers. The crucial difference? Rupeezy offers 100% brokerage sharing and zero joining fee—which traditional brokers simply don't match. This means pure profit for you from day one. Shall I send a quick 1-minute comparison to show you how much more you could be earning?"
            },
            "no_contacts": {
                "keywords": ["no contacts", "don't know people", "network", "kisko refer", "not enough", "who will join"],
                "severity": 0.4,
                "rebuttal": "That's a very common concern! But here is the secret: you don't need a massive network. Since Rupeezy has zero joining fee, onboarding your first few clients from your immediate circle is frictionless. Plus, we provide complete marketing materials to help you scale automatically. Ready to start with just 3 people?"
            },
            "trustworthy": {
                "keywords": ["trust", "safe", "scam", "real", "vishwas", "trustworthy", "reliable", "genuine"],
                "severity": 0.8,
                "rebuttal": "Trust is everything, and your concern is perfectly valid. Rupeezy is a fully registered, SEBI-compliant broker with over 20 years of proven market presence. More importantly, to ensure complete transparency, our APs receive daily payouts directly to their bank accounts. No waiting. Does that give you confidence to proceed?"
            },
            "support": {
                "keywords": ["support", "who handles", "customer care", "help", "client service"],
                "severity": 0.3,
                "rebuttal": "That's the best part—we handle 100% of the client support! As a partner, your only focus is acquisition. Rupeezy's dedicated backend and tech teams take care of KYC, onboarding, and day-to-day trade assistance. It's completely hands-off for you. Shall we get your partner account set up?"
            },
            "call_later": {
                "keywords": ["call later", "busy", "not now", "baad mein", "time nahi"],
                "severity": 0.7,
                "rebuttal": "No problem at all, I highly value your time! I'll drop our short presentation and the zero-fee signup link on WhatsApp for you to review at your convenience. Can our RM schedule a quick 2-minute demo call for you tomorrow morning?"
            }
        }
        
    def detect_objection(self, user_text: str) -> dict:
        """
        Detects objections, calculates severity, and retrieves the optimal rebuttal.
        """
        user_text = user_text.lower()
        
        detected_objections = []
        highest_severity = 0.0
        primary_rebuttal = ""
        primary_type = ""
        
        for obj_id, data in self.objections.items():
            if any(kw in user_text for kw in data["keywords"]):
                detected_objections.append(obj_id)
                if data["severity"] > highest_severity:
                    highest_severity = data["severity"]
                    primary_rebuttal = data["rebuttal"]
                    primary_type = obj_id
                    
        return {
            "objection_detected": len(detected_objections) > 0,
            "objection_types": detected_objections,
            "primary_type": primary_type,
            "suggested_rebuttal": primary_rebuttal,
            "severity": highest_severity
        }
