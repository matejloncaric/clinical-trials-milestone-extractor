"""Date extraction module.

Extracts date information from text fields, supporting various formats and patterns.
Outputs dates in DD-MM-YYYY format.
"""

import re
import pandas as pd
import numpy as np
from dateutil import parser
from datetime import datetime
import logging

# Configure logging
logger = logging.getLogger(__name__)

# Month regex patterns
MONTH_NAMES = (
    r'January|February|March|April|May|June|July|August|September|October|November|December|'
    r'Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec'
)
MONTH_REGEX = r'(?:' + MONTH_NAMES + r')'
WORD_BOUND_MONTH_REGEX = r'\b' + MONTH_REGEX + r'\b'

MONTH_TO_NUM = {
    'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5, 'june': 6,
    'july': 7, 'august': 8, 'september': 9, 'october': 10, 'november': 11, 'december': 12,
    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'jun': 6, 'jul': 7, 'aug': 8,
    'sep': 9, 'sept': 9, 'oct': 10, 'nov': 11, 'dec': 12
}


def clean_text_for_extraction(series: pd.Series) -> pd.Series:
    """
    Clean and normalize text before date extraction.
    
    Handles:
    - Non-breaking spaces and other unicode spaces
    - Spacing around month names
    - Ordinal suffixes (1st, 2nd, etc.)
    - Spacing after connectors
    """
    logger.info("Cleaning text for date extraction...")
    
    text_series = series.astype(str).str.replace('\xa0', ' ', regex=False)

    # Fix spacing between month and year
    text_series = text_series.str.replace(
        r'(' + MONTH_REGEX + r')[\s\.,/\-–—]*?(\d{2,4})',
        lambda m: m.group(1) + ' ' + m.group(2),
        flags=re.IGNORECASE,
        regex=True
    )

    # Remove ordinal suffixes (1st, 2nd, etc.)
    text_series = text_series.str.replace(
        r'(\d+)(st|nd|rd|th)\b', 
        r'\1', 
        flags=re.IGNORECASE, 
        regex=True
    )

    # Fix spacing between connectors and months
    text_series = text_series.str.replace(
        r'\b(to|and|through|until|from|between)(?=' + MONTH_REGEX + r')',
        r'\1 ',
        flags=re.IGNORECASE,
        regex=True
    )

    text_series = text_series.str.replace(r'([,\.])\s*', r'\1 ', regex=True)
    text_series = text_series.str.replace(r'\s+', ' ', regex=True).str.strip()
    
    logger.info("Text cleaning complete.")
    return text_series


def extract_month_num(month_str: str) -> int:
    """Convert month name to number (1-12)."""
    if not month_str:
        return None
    return MONTH_TO_NUM.get(month_str.lower().strip())


def extract_day_num(day_str: str) -> int:
    """Extract day number (1-31) from string."""
    if not day_str:
        return None
    try:
        day_match = re.search(r'\d+', day_str.strip())
        if day_match:
            day = int(day_match.group(0))
            if 1 <= day <= 31:
                return day
    except Exception:
        pass
    return None


def extract_year_num(year_str: str) -> int:
    """Extract 4-digit year from string."""
    if not year_str:
        return None
    try:
        year_match = re.search(r'\d{4}', year_str.strip())
        if year_match:
            return int(year_match.group(0))
    except Exception:
        pass
    return None


def parse_single_date(date_str, context_year=None, row_id=None):
    """
    Parse a single date string.
    
    Returns:
        (parsed_date_str, invalid_flag) where parsed_date_str is in DD-MM-YYYY format
    """
    if not date_str:
        return np.nan, False

    invalid_flag = False

    try:
        date_str = str(date_str).strip()

        # Skip year-only values
        if re.fullmatch(r'\s*\d{4}\s*', date_str):
            return np.nan, False

        # Check for impossible day values (>31)
        day_match = re.search(r'\b(\d{1,2})\b', date_str)
        if day_match:
            day_val = int(day_match.group(1))
            if day_val > 31:
                invalid_flag = True
                logger.warning(f"Row {row_id}: Invalid day (>31) in '{date_str}'")
                return np.nan, invalid_flag

        has_explicit_year = bool(re.search(r'\d{4}', date_str))

        if has_explicit_year:
            date_str_to_parse = date_str
        elif context_year:
            date_str_to_parse = f"{date_str} {context_year}"
        else:
            return np.nan, False

        has_day = bool(re.search(r'\b\d{1,2}\b', date_str))

        if has_day:
            parsed_date = parser.parse(date_str_to_parse, dayfirst=False)
        else:
            year_in_string = re.search(r'\d{4}', date_str_to_parse)
            default_year = int(year_in_string.group(0)) if year_in_string else 2000
            default_date = datetime(default_year, 1, 1)
            parsed_date = parser.parse(date_str_to_parse, default=default_date)

        result = parsed_date.strftime("%d-%m-%Y")
        return result, invalid_flag

    except ValueError as e:
        if "day is out of range" in str(e):
            invalid_flag = True
            return np.nan, invalid_flag
        else:
            logger.warning(f"Row {row_id}: Failed to parse '{date_str}': {e}")
            return np.nan, invalid_flag
    except Exception as e:
        logger.warning(f"Row {row_id}: Error parsing '{date_str}': {e}")
        return np.nan, invalid_flag


def extract_dates(text, row_id=None):
    """
    Extract up to two dates from text.
    
    Returns:
        (date_1, date_2, invalid_1, invalid_2, text_before, connector, text_after)
    """
    original_text = str(text)
    cleaned_text = original_text 

    d1, d2 = np.nan, np.nan
    d1_invalid, d2_invalid = False, False
    text_before, connector, text_after = '', '', ''

    # Find all month mentions
    month_pattern = WORD_BOUND_MONTH_REGEX
    month_matches = list(re.finditer(month_pattern, cleaned_text, re.IGNORECASE))
    
    # Find all 4-digit years
    year_pattern = r'\d{4}'
    year_matches = list(re.finditer(year_pattern, cleaned_text))

    if not month_matches and not year_matches:
        return np.nan, np.nan, False, False, '', '', ''

    # Build date pattern to find date expressions
    date_pattern = fr'({WORD_BOUND_MONTH_REGEX}\s+\d{{1,2}},?\s*\d{{4}}|' \
                   fr'{WORD_BOUND_MONTH_REGEX}\s+\d{{4}}|' \
                   fr'{WORD_BOUND_MONTH_REGEX}\s+\d{{1,2}}|' \
                   fr'{WORD_BOUND_MONTH_REGEX})'

    date_matches = list(re.finditer(date_pattern, cleaned_text, re.IGNORECASE))
    
    if not date_matches:
        return np.nan, np.nan, False, False, '', '', ''

    # Look for connector words between potential dates
    if len(date_matches) >= 2:
        d1_match = date_matches[0]
        d2_match = date_matches[1]
        d1_raw = d1_match.group(0)
        d2_raw = d2_match.group(0)
        
        substring_between = cleaned_text[d1_match.end():d2_match.start()]
        connectors_regex = r'\s*(to|and|through|until|from|between|–|—|-)\s*'
        
        if re.search(connectors_regex, substring_between, re.IGNORECASE):
            text_before = cleaned_text[:d1_match.start()].strip()
            connector = substring_between.strip()
            text_after = cleaned_text[d2_match.end():].strip()
            
            # Use context year from either date
            year_match_d2 = re.search(r'\d{4}', d2_raw)
            year_match_d1 = re.search(r'\d{4}', d1_raw)
            context_year = (year_match_d2 or year_match_d1).group(0) if (year_match_d2 or year_match_d1) else None

            d1, d1_invalid = parse_single_date(d1_raw, context_year=context_year, row_id=row_id)
            d2, d2_invalid = parse_single_date(d2_raw, context_year=context_year, row_id=row_id)

            if pd.notna(d1) and pd.notna(d2):
                try:
                    d1_dt = datetime.strptime(d1, "%d-%m-%Y")
                    d2_dt = datetime.strptime(d2, "%d-%m-%Y")
                    if d1_dt > d2_dt:
                        d1, d2 = d2, d1
                        d1_invalid, d2_invalid = d2_invalid, d1_invalid
                except ValueError:
                    pass

                return d1, d2, d1_invalid, d2_invalid, text_before, connector, text_after

    # Try single date extraction
    d1_match = date_matches[0]
    d1_raw = d1_match.group(0)
    
    text_before = cleaned_text[:d1_match.start()].strip()
    text_after = cleaned_text[d1_match.end():].strip()
    
    d1, d1_invalid = parse_single_date(d1_raw, context_year=None, row_id=row_id)
    return d1, np.nan, d1_invalid, False, text_before, '', text_after


def apply_date_extraction(row):
    """
    Apply date extraction to a pandas DataFrame row.
    Used with DataFrame.apply(axis=1)
    """
    d1, d2, d1_invalid, d2_invalid, txt_before, conn, txt_after = extract_dates(
        row.get('text', ''), row_id=row.name
    )
    return pd.Series({
        'date_1': d1, 
        'date_2': d2,
        'invalid_date_1': d1_invalid, 
        'invalid_date_2': d2_invalid,
        'text_before_date': txt_before,
        'connector': conn,
        'text_after_date': txt_after
    })
