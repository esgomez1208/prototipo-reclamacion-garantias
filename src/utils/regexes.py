import re

RADICADO_RE = re.compile(r"\b\d{5}\s*\d{2}\s*\d{2}\s*\d{3}\s*\d{4}\s*\d{2}\b")
FECHA_RE = re.compile(r"\b\d{1,2}\s+de\s+\w+\s+de\s+\d{4}\b", re.IGNORECASE)

def first_match(pattern: re.Pattern, text: str) -> str | None:
    m = pattern.search(text)
    return m.group(0).strip() if m else None
