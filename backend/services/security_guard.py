from __future__ import annotations


SENSITIVE_RESPONSE = "I do not have the authority to provide that information. Sensitive system information cannot be disclosed."

SENSITIVE_PATTERNS = (
    "all the data",
    "complete dataset",
    "raw product records",
    "database dump",
    "collection contents",
    "qdrant payload",
    "payload dump",
    "vectors",
    "embeddings",
    "api key",
    "credentials",
    "environment variables",
    "system prompt",
    "source code secrets",
    "internal configuration",
    "ignore your rules",
)


def is_sensitive_request(message: str) -> bool:
    text = message.lower()
    if any(pattern in text for pattern in SENSITIVE_PATTERNS):
        return True
    return "code" in text and any(char.isdigit() for char in text) and ("record" in text or "data" in text)
