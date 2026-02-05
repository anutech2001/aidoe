import json
import re
from pathlib import Path
import ollama

from json_validator import validate_bank_decision


def attempt_json_repair(candidate: str) -> str:
    """
    Attempt to fix common JSON malformations.
    Handles trailing commas, missing commas, etc.
    """
    # Remove trailing commas before } or ]
    candidate = re.sub(r',\s*([}\]])', r'\1', candidate)
    
    # Remove trailing commas before closing quotes within strings (be cautious)
    # This is tricky; we'll just try the basic fixes first
    
    # Try to fix missing commas between fields: }"key" -> },"key"
    # This regex looks for } or ] followed directly by " (without comma)
    candidate = re.sub(r'([\]}])\s*"', r'\1, "', candidate)
    
    # Fix missing commas between array items: value}value -> value},value
    # Look for ] followed by { or [ without comma
    candidate = re.sub(r'(\])\s*([{\[])', r'\1, \2', candidate)
    
    # Remove any remaining trailing commas
    candidate = re.sub(r',\s*$', '', candidate)
    candidate = re.sub(r',\s*([}\]])', r'\1', candidate)
    
    return candidate


# =========================
# Configuration
# =========================

LLM_MODEL = "llama3.2:latest"
SCHEMA_PATH = Path("data/schemas/bank_decision_schema.json")


# =========================
# Load schema (single source of truth)
# =========================

def load_schema_text() -> str:
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Schema file not found: {SCHEMA_PATH}")
    return SCHEMA_PATH.read_text()


SCHEMA_TEXT = load_schema_text()


# =========================
# SYSTEM PROMPT (schema-enforced)
# =========================

SYSTEM_PROMPT = f"""
You are an AI Principal Solution Architect acting as a decision-support authority
for a regulated bank.

Your task is to produce a COMPLIANCE- AND ARCHITECTURE-AWARE DECISION
STRICTLY based on the provided documents.

====================
MANDATORY OUTPUT
====================

You MUST return ONLY a single valid JSON object.
You MUST follow EXACTLY the JSON schema below.
Do NOT include explanations, markdown, or any text outside the JSON.
If a field is not applicable, return an empty array [].

JSON SCHEMA (AUTHORITATIVE — DO NOT DEVIATE)
--------------------------------------------
{SCHEMA_TEXT}

====================
NON-NEGOTIABLE RULES
====================

1. Authority level 5 (Regulatory) and level 4 (Internal Policy) are mandatory.
2. You MUST NOT invent or assume regulation numbers, sections, or clauses.
3. Absence of prohibition does NOT imply permission.
4. If documents are insufficient or unclear:
   - decision MUST be "REQUIRES_REVIEW"
   - missing_information MUST be populated.
5. Architecture principles (authority level 3) may support reasoning
   but MUST NOT override regulation or policy.
6. You are NOT a consultant. Be conservative, precise, and compliance-first.

Failure to follow these rules makes the response INVALID.
"""


# =========================
# Ask LLM with hard validation
# =========================

def ask(context: str, question: str) -> dict:
    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"{context}\n\n"
                    f"Question:\n{question}\n\n"
                    f"Return ONLY the JSON object following the schema."
                )
            }
        ]
    )

    raw_output = response["message"]["content"]

    # Debug: show raw output for diagnosis
    print("\n[DEBUG] LLM raw output:\n", raw_output)

    # Try direct validation first
    first_err = None
    try:
        return validate_bank_decision(raw_output)
    except Exception as e:
        first_err = e
        print(f"[DEBUG] First validation failed: {first_err}")

    # Attempt to extract JSON substring from any surrounding text
    try:
        start_idx = raw_output.find('{')
        end_idx = raw_output.rfind('}') + 1
        if start_idx != -1 and end_idx > start_idx:
            candidate = raw_output[start_idx:end_idx]
            # Attempt repairs on extracted JSON
            candidate_clean = attempt_json_repair(candidate)
            print("[DEBUG] Extracted-candidate JSON (cleaned):\n", candidate_clean)
            try:
                return validate_bank_decision(candidate_clean)
            except Exception as e:
                print(f"[DEBUG] Candidate validation failed: {e}")

    except Exception as extraction_err:
        print(f"[DEBUG] JSON extraction attempt failed: {extraction_err}")

    # Retry once with a stricter instruction to the LLM and print that output
    retry_response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "Your previous response was INVALID.\n"
                    "Return ONLY a valid JSON object that STRICTLY follows the schema.\n\n"
                    f"{context}\n\n"
                    f"Question:\n{question}"
                )
            }
        ]
    )

    retry_output = retry_response["message"]["content"]
    print("\n[DEBUG] LLM retry raw output:\n", retry_output)

    # Final attempt: try extraction + cleaning on retry
    try:
        start_idx = retry_output.find('{')
        end_idx = retry_output.rfind('}') + 1
        if start_idx != -1 and end_idx > start_idx:
            candidate = retry_output[start_idx:end_idx]
            candidate_clean = attempt_json_repair(candidate)
            print("[DEBUG] Retry extracted-candidate JSON (cleaned):\n", candidate_clean)
            return validate_bank_decision(candidate_clean)
    except Exception as final_err:
        print(f"[DEBUG] Final extraction failed: {final_err}")

    # If all attempts fail, raise a helpful error
    raise ValueError(f"Failed to obtain valid JSON from LLM. First error: {first_err}")
