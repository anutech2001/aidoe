import json
from typing import Any


def _ensure_list(value: Any) -> list:
    if isinstance(value, list):
        return value
    if value is None:
        return []
    if isinstance(value, str):
        s = value.strip()
        return [] if s == "" else [s]
    return [value]


def validate_bank_decision(output: str) -> dict:
    """
    Parse and normalize the LLM JSON output into the expected schema.
    This function is forgiving with common LLM formatting issues and will
    coerce types where reasonable (e.g., `decision` as a single-item list -> str,
    string list fields -> wrapped into lists, missing optional fields -> defaults).
    """
    try:
        data = json.loads(output)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON output: {e}")

    if not isinstance(data, dict):
        raise ValueError("Top-level JSON must be an object/dict")

    # Coerce decision to string if provided as list
    if "decision" in data:
        if isinstance(data["decision"], list):
            data["decision"] = str(data["decision"][0]) if data["decision"] else ""
        else:
            data["decision"] = str(data["decision"]) if data["decision"] is not None else ""
    else:
        raise ValueError("Missing required field: decision")

    # Ensure required string field
    if "decision_summary" not in data:
        data["decision_summary"] = ""
    else:
        data["decision_summary"] = str(data["decision_summary"]) if data["decision_summary"] is not None else ""

    # Ensure list fields exist and are lists
    list_fields = [
        "blocking_constraints",
        "supporting_evidence",
        "assumptions",
        "missing_information",
        "risk_notes",
    ]

    for field in list_fields:
        if field not in data:
            data[field] = []
        else:
            data[field] = _ensure_list(data[field])

    # Confidence level: default to LOW if missing
    if "confidence_level" not in data or not data["confidence_level"]:
        data["confidence_level"] = "LOW"
    else:
        data["confidence_level"] = str(data["confidence_level"]).upper()

    # Validate values
    if data["decision"] not in ["ALLOWED", "NOT_ALLOWED", "REQUIRES_REVIEW"]:
        raise ValueError("Invalid decision value")

    if data["confidence_level"] not in ["HIGH", "MEDIUM", "LOW"]:
        raise ValueError("Invalid confidence_level value")

    return data
