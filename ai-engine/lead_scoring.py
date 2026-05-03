class LeadScorer:
    def __init__(self):
        self.base_score = 50
        
    def score_lead(self, memory_summary: dict, total_interactions: int) -> dict:
        """
        Production-grade lead scoring using sentiment progression, objection severity,
        and engagement depth to calculate conversion probability.
        """
        score = self.base_score
        
        sentiment_progression = memory_summary.get("sentiment_progression", [])
        current_sentiment = sentiment_progression[-1] if sentiment_progression else "Neutral"
        objection_history = memory_summary.get("objection_history", [])
        
        # 1. Sentiment Trend Impact
        if current_sentiment == "Positive":
            score += 25
            # Dynamic Bonus: Overcoming initial hesitation strongly signals conversion
            if len(sentiment_progression) > 1 and sentiment_progression[0] in ["Negative", "Hesitant"]:
                score += 15
        elif current_sentiment == "Hesitant":
            score -= 10
        elif current_sentiment == "Negative":
            score -= 25
            
        # 2. Objection Severity Impact (Sponsor-Specific Calibration)
        total_severity = sum([obj["severity"] for obj in objection_history])
        
        # A little objection is normal in sales. Unresolved high severity is risky.
        if len(objection_history) == 0:
            score += 15
        else:
            score -= (total_severity * 15)
            
        # 3. Engagement Depth Quality
        if total_interactions >= 4:
            score += 15 # Deep engagement
        elif total_interactions >= 2:
            score += 5
            
        # 4. Calibration & Conversion Probability Mapping
        score = max(0, min(100, score))
        probability = round(score / 100.0, 2)
        
        # Tuned Thresholds for Enterprise Accuracy
        if score >= 80:
            category = "Hot"
        elif score >= 55:
            category = "Warm"
        else:
            category = "Cold"
            
        return {
            "score": category,
            "confidence_metric": score,
            "conversion_probability": probability
        }
