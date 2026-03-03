"""Numerical value extraction module.

Extracts numerical counts (e.g., sample size, number of participants) from text.
"""

import re
import unicodedata
from typing import Optional


def normalize_text(text: str) -> str:
    """Normalize unicode and collapse whitespace."""
    try:
        text = unicodedata.normalize('NFKC', text)
    except Exception:
        pass

    # Fix common encoding issues
    mojibake_map = {
        'â€™': ''',
        'â€œ': '"',
        'â€"': '–',
        'â€"': '—',
        'â€˜': ''',
    }
    for k, v in mojibake_map.items():
        if k in text:
            text = text.replace(k, v)

    # Normalize spaces
    for ch in ('\u00A0', '\u2009', '\u202F'):
        text = text.replace(ch, ' ')
    
    return re.sub(r'\s+', ' ', text).strip()


def extract_numerical_value(text: str) -> Optional[int]:
    """
    Extract a numerical count from text.
    
    Handles:
    - Parenthetical notation: (n=123), (N = 456)
    - Natural language: "123 participants", "456 subjects"
    - Grouped thousands: 1,234 or 1 234
    
    Returns:
        int: The largest valid numerical value found, or None
    """
    if not isinstance(text, str):
        return None

    text = normalize_text(text)

    # Pattern for numbers with optional thousands separators
    num_pattern = r'(?:\d{1,3}(?:[ ,]\s?\d{3})+|\d+)'

    # Keywords that commonly precede counts
    subject_words = r'(?:patients|participants|subjects|individuals|adults|cases|controls|volunteers|women|men|children|samples|animals)'
    
    # Multiple patterns to try
    patterns = [
        rf'\(.*?[nN]\s*=\s*({num_pattern}).*?\)',  # (n=123) notation
        rf'[nN]\s*=\s*({num_pattern})',             # N = 123
        rf'{subject_words}\s*[:\-–—]?\s*({num_pattern})',  # "participants: 123"
        rf'(?:sample size|cohort|group size)\s+(?:of|:)\s*({num_pattern})',  # "sample size of 456"
    ]

    candidates = []
    
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            try:
                # Extract the number and remove separators
                num_str = match.group(1).replace(',', '').replace(' ', '')
                num = int(num_str)
                
                if num > 0:
                    candidates.append(num)
            except (ValueError, AttributeError):
                continue

    # Return largest value found
    return max(candidates) if candidates else None


def extract_from_multiple_columns(*columns):
    """
    Extract numerical value from multiple text columns, trying each in order.
    
    Returns the first non-None value found across columns.
    """
    for col in columns:
        if col is not None:
            value = extract_numerical_value(col)
            if value is not None:
                return value
    return None
