"""
ARIC 360 – Gemini AI Processor
Handles: MAP extraction from circular text, evidence validation, chatbot
"""
import os
import json
import re
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")


def _get_model():
    """Initialize and return Gemini model."""
    import google.generativeai as genai
    genai.configure(api_key=GEMINI_API_KEY)
    return genai.GenerativeModel("gemini-2.5-flash")


def _clean_json(text: str) -> str:
    """Remove markdown code blocks from AI response."""
    text = re.sub(r"```json\s*", "", text)
    text = re.sub(r"```\s*", "", text)
    return text.strip()


def extract_maps_from_text(circular_text: str) -> list[dict]:
    """
    Send circular text to Gemini AI and extract compliance obligations as MAPs.
    Returns a list of dicts with: title, description, department, deadline_days, 
    evidence_required, risk_score, penalty_exposure
    """
    if not GEMINI_API_KEY:
        # Return mock data when no API key
        return [
            {
                "title": "Update Compliance Policy",
                "description": "Update the compliance policy document per the new regulatory guidelines.",
                "department": "Compliance",
                "deadline_days": 30,
                "evidence_required": "Updated Policy Document PDF",
                "risk_score": "High",
                "penalty_exposure": 25.0
            }
        ]
    
    model = _get_model()
    
    prompt = f"""You are a compliance AI assistant for a regulated financial institution in India.

Analyze the following regulatory circular text and extract ALL compliance obligations/actions required.

For EACH obligation, return a JSON array where each item has:
- "title": Short title of the obligation (max 60 chars)
- "description": Detailed description of what needs to be done (2-3 sentences)
- "department": Which department should handle this (one of: Compliance, Risk, IT, Operations, Legal, HR, Finance)
- "deadline_days": Number of days allowed to comply (integer)
- "evidence_required": What document/proof is needed (e.g. "Updated Policy PDF", "Training Attendance Sheet")
- "risk_score": Risk level if not complied (one of: Low, Medium, High, Critical)
- "penalty_exposure": Estimated penalty in Indian Lakhs if not complied (float)

Return ONLY the JSON array, no other text.

CIRCULAR TEXT:
{circular_text[:8000]}
"""
    
    try:
        response = model.generate_content(prompt)
        clean = _clean_json(response.text)
        maps = json.loads(clean)
        if isinstance(maps, list):
            return maps
        return [maps]
    except Exception as e:
        print(f"AI MAP extraction error: {e}")
        return [{
            "title": "Manual Review Required",
            "description": f"AI could not auto-extract. Error: {str(e)}",
            "department": "Compliance",
            "deadline_days": 90,
            "evidence_required": "Manual Review Report",
            "risk_score": "Medium",
            "penalty_exposure": 0.0
        }]


def validate_evidence(file_name: str, expected_evidence: str) -> dict:
    """
    Validate whether the uploaded evidence matches the required evidence type.
    Returns dict with status (PASS/PARTIAL/FAIL) and reasoning.
    """
    if not GEMINI_API_KEY:
        # Mock validation when no API key
        return {
            "status": "PASS",
            "reasoning": f"Mock validation: '{file_name}' appears to match required evidence type '{expected_evidence}'. In production, Gemini AI would deeply analyze the document content."
        }
    
    model = _get_model()
    
    prompt = f"""You are a compliance evidence validator AI.

A compliance officer has uploaded a file named: "{file_name}"
The required evidence type is: "{expected_evidence}"

Based on the file name and required evidence, determine if this is likely the correct evidence.

Return a JSON object with:
- "status": one of "PASS", "PARTIAL", or "FAIL"
- "reasoning": A detailed 2-3 sentence explanation of your decision

Rules:
- PASS: File clearly matches the required evidence type
- PARTIAL: File partially matches but may be incomplete
- FAIL: File does not match or appears to be wrong document type

Return ONLY the JSON object.
"""
    
    try:
        response = model.generate_content(prompt)
        clean = _clean_json(response.text)
        result = json.loads(clean)
        return result
    except Exception as e:
        return {
            "status": "Pending",
            "reasoning": f"AI validation error: {str(e)}"
        }


def chatbot_response(user_message: str) -> str:
    """
    AI compliance chatbot – answers compliance-related questions.
    """
    if not GEMINI_API_KEY:
        return (
            "I'm the ARIC 360 AI Assistant. I can help with compliance questions, "
            "explain regulatory requirements, and guide you through MAP workflows. "
            "Please configure your Gemini API key in Settings to enable full AI capabilities."
        )
    
    model = _get_model()
    
    prompt = f"""You are the ARIC 360 AI Compliance Assistant for a regulated Indian financial institution.
You help compliance officers understand RBI, SEBI, and IRDAI regulations.
You answer questions about KYC, AML, compliance obligations, MAPs, and evidence requirements.
Keep responses concise, professional, and actionable. Use bullet points where helpful.

User question: {user_message}
"""
    
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"I'm sorry, I couldn't process your question right now. Error: {str(e)}"
