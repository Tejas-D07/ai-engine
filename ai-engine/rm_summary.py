class RMSummaryEngine:
    def __init__(self):
        pass
        
    def generate_summary(self, memory_summary: dict, scoring_result: dict) -> dict:
        """
        Generates contextual summaries and optimal follow-up intelligence
        formatted cleanly for the final JSON API output.
        """
        score_cat = scoring_result["score"]
        objections = [obj["type"] for obj in memory_summary.get("objection_history", [])]
        sentiment = memory_summary.get("current_sentiment", "Neutral")
        
        # Advanced Action Triggering based on context
        if score_cat == "Hot":
            next_action = "IMMEDIATE_RM_HANDOFF"
        elif score_cat == "Warm":
            if "call_later" in objections:
                next_action = "SCHEDULE_CALL_TOMORROW"
            else:
                next_action = "SEND_WHATSAPP_BROCHURE_AND_FOLLOW_UP"
        else:
            next_action = "NURTURE_DRIP_CAMPAIGN"
            
        objection_text = f"Objections raised: {', '.join(objections)}." if objections else "No objections raised."
        
        # Follow-up timing intelligence
        follow_up = "Immediate" if score_cat == "Hot" else "24 Hours" if score_cat == "Warm" else "7 Days"
        
        summary_text = f"Lead engaged for {memory_summary['history_length']} turns. {objection_text} Sentiment evolved to {sentiment}. Recommended follow-up: {follow_up}."
                       
        return {
            "summary": summary_text,
            "sentiment": sentiment,
            "next_action": next_action
        }
