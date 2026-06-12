import os
import sys

# ensure we can import from backend
sys.path.append(os.path.dirname(__file__))

from ai_processor import chatbot_response, extract_maps_from_text

print("--- Chatbot Test ---")
try:
    resp = chatbot_response("Hello, how are you?")
    print("Response:", resp)
except Exception as e:
    print("Error:", str(e))

print("\n--- Map Extraction Test ---")
sample_text = "The RBI has mandated that all new credit cards issued starting next month must enforce multi-factor authentication for cross-border transactions. This must be implemented by IT within 30 days."
try:
    maps = extract_maps_from_text(sample_text)
    print("Extracted MAPs:", maps)
except Exception as e:
    print("Error:", str(e))
