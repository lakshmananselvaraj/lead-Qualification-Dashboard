import re
from typing import List


def clean_text(text: str) -> str:
    try:
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        return text
    except Exception:
        return text


def extract_keywords(text: str) -> List[str]:
    try:
        keywords = [
            "pricing", "demo", "trial", "implementation", "rollout",
            "migration", "integration", "onboarding", "contract", "purchase",
            "budget", "cost", "quote", "proposal", "estimate",
            "urgent", "immediate", "asap", "soon", "quickly"
        ]
        
        text_lower = text.lower()
        found_keywords = [kw for kw in keywords if kw in text_lower]
        
        return found_keywords
    except Exception:
        return []


def truncate_text(text: str, max_length: int = 500) -> str:
    try:
        if len(text) <= max_length:
            return text
        return text[:max_length] + "..."
    except Exception:
        return text


def extract_email(text: str) -> str:
    try:
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(pattern, text)
        if match:
            return match.group(0)
        return None
    except Exception:
        return None


def extract_phone(text: str) -> str:
    try:
        pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
        match = re.search(pattern, text)
        if match:
            return match.group(0)
        return None
    except Exception:
        return None

