"""Deterministic redaction applied inside tools before anything reaches an agent."""
import re

PATTERNS = {
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
    "EMAIL": r"\b[\w.+-]+@[\w-]+\.[a-z]{2,}\b",
    "PHONE": r"\b(?:\+1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b",
    "MRN": r"\bMRN\W{0,3}\d{5,}\b",
}
PHI_COLUMNS = {"name", "first_name", "last_name", "dob", "ssn", "email", "phone", "address", "mrn"}


def redact_text(text: str) -> str:
    for label, pattern in PATTERNS.items():
        text = re.sub(pattern, f"[{label}]", text, flags=re.I)
    return text


def redact_row(row: dict) -> dict:
    return {k: ("[REDACTED]" if k.lower() in PHI_COLUMNS else redact_text(v) if isinstance(v, str) else v)
            for k, v in row.items()}
