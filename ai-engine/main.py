import json
import time
import uuid
from prompt_engine import PromptEngine
from conversation_memory import ConversationMemory

def print_separator(title=""):
    if title:
        print(f"\n{title:=^80}\n")
    else:
        print("\n" + "="*80 + "\n")

def run_scenario(scenario_name: str, interactions: list):
    print_separator(f" SCENARIO: {scenario_name} ")
    
    engine = PromptEngine()
    memory = ConversationMemory()
    lead_id = f"LEAD_{uuid.uuid4().hex[:6].upper()}"
    
    for i, user_input in enumerate(interactions):
        print(f"👤 [LEAD]: {user_input}")
        
        start_time = time.time()
        result = engine.process_turn(lead_id, user_input, memory)
        latency = round((time.time() - start_time) * 1000, 2)
        
        print(f"🤖 [VANI AI]: {result['response']}")
        print(f"⚡ [METRICS]: Score: {result['score']} ({result['confidence_metric']}) | Sentiment: {result['sentiment']} | Latency: {latency}ms")
        
        if i == len(interactions) - 1:
            print("\n📦 FINAL INTEGRATION JSON PAYLOAD 📦")
            print(json.dumps(result, indent=2))
        
        print("-" * 80)
        time.sleep(1)

def run_all_demos():
    print_separator(" INITIALIZING RUPEEZY AI CORE (PRODUCTION MODE) ")
    
    # Scenario 1: Warm -> Hot Conversion Journey with Objections
    scenario_1 = [
        "Hi, I want to become a partner but I have no contacts. Who will join me?",
        "Okay, that makes sense. Sahi lag raha hai. But is Rupeezy trustworthy?",
        "Great, what about the joining fee?",
        "Yes, I am ready to start! Please send the link."
    ]
    
    # Scenario 2: Existing Broker to Nurture
    scenario_2 = [
        "I saw your ad, but I am already using Zerodha.",
        "Acha. I am busy right now, call me later."
    ]
    
    # Scenario 3: Multilingual Quick Close
    scenario_3 = [
        "Mujhe aapke partner program ke baare mein janna hai. Joining fee kya hai?",
        "Theek hai, mujhe link bhejo."
    ]

    run_scenario("Warm -> Hot Conversion Journey", scenario_1)
    run_scenario("Existing Broker to Nurture", scenario_2)
    run_scenario("Multilingual Quick Close", scenario_3)

if __name__ == "__main__":
    run_all_demos()
