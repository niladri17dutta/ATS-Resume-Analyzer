"""
analyzer.py
-----------
NLP analysis utilities for resume text using spaCy.
"""

import spacy
from typing import List, TypedDict

# Load the English model once at module level to avoid repeated disk I/O.
# Run `python -m spacy download en_core_web_sm` if this model is not installed.
try:
    _nlp = spacy.load("en_core_web_sm")
except OSError as exc:
    raise RuntimeError(
        "spaCy model 'en_core_web_sm' not found. "
        "Install it with: python -m spacy download en_core_web_sm"
    ) from exc


def extract_keywords(text: str) -> List[str]:
    """
    Extract meaningful keywords from the given text using spaCy.

    Filtering rules applied to every token:
      - Must be alphabetic (rejects numbers, punctuation, symbols)
      - Must not be a spaCy stopword (removes 'the', 'is', 'and', etc.)
      - Must not be whitespace-only

    Args:
        text (str): Raw text to analyse (e.g. resume content).

    Returns:
        List[str]: Deduplicated list of lowercase keywords, preserving
                   first-occurrence order.

    Example:
        >>> extract_keywords("Python developer with Flask and SQL experience.")
        ['python', 'developer', 'flask', 'sql', 'experience']
    """
    if not text or not text.strip():
        return []

    doc = _nlp(text)

    seen: set[str] = set()
    keywords: List[str] = []

    for token in doc:
        # Apply all three filters in a single guard clause
        if not token.is_alpha or token.is_stop or token.is_space:
            continue

        word = token.text.lower()

        # Deduplicate while preserving insertion order
        if word not in seen:
            seen.add(word)
            keywords.append(word)

    return keywords


# ---------------------------------------------------------------------------
# Result schema
# ---------------------------------------------------------------------------

class MatchResult(TypedDict):
    """Structured result returned by compare_resume_to_job."""
    score: float           # Match percentage  (0.0 – 100.0)
    matched: List[str]     # Keywords present in both resume and JD
    missing: List[str]     # Keywords in JD but absent from resume
    resume_keywords: List[str]   # All keywords extracted from the resume
    jd_keywords: List[str]       # All keywords extracted from the job description


# ---------------------------------------------------------------------------
# Comparison function
# ---------------------------------------------------------------------------

def compare_resume_to_job(resume_text: str, job_description: str) -> MatchResult:
    """
    Compare a resume against a job description and compute an ATS match score.

    Algorithm:
      1. Extract keywords from both texts via extract_keywords().
      2. Convert each keyword list to a set for O(1) membership checks.
      3. Matched  = resume_keywords ∩ jd_keywords
         Missing  = jd_keywords − resume_keywords
      4. Score (%) = (|matched| / |jd_keywords|) × 100
         → Returns 0.0 if the job description yields no keywords (division-by-zero guard).

    Args:
        resume_text (str): Plain text extracted from the candidate's resume.
        job_description (str): Plain text of the target job posting.

    Returns:
        MatchResult: A TypedDict with keys:
            - score          (float)  : Match percentage, two decimal places.
            - matched        (List[str]): Keywords found in both texts.
            - missing        (List[str]): JD keywords absent from the resume.
            - resume_keywords(List[str]): All resume keywords.
            - jd_keywords    (List[str]): All job description keywords.

    Example:
        >>> result = compare_resume_to_job(resume_text, jd_text)
        >>> print(result["score"])   # e.g. 72.41
        >>> print(result["missing"]) # e.g. ['kubernetes', 'terraform']
    """
    resume_keywords: List[str] = extract_keywords(resume_text)
    jd_keywords: List[str] = extract_keywords(job_description)

    resume_set: set[str] = set(resume_keywords)
    jd_set: set[str] = set(jd_keywords)

    matched: List[str] = sorted(resume_set & jd_set)
    missing: List[str] = sorted(jd_set - resume_set)

    # Guard: avoid ZeroDivisionError when the JD has no extractable keywords
    if not jd_set:
        score = 0.0
    else:
        score = round((len(matched) / len(jd_set)) * 100, 2)

    return MatchResult(
        score=score,
        matched=matched,
        missing=missing,
        resume_keywords=resume_keywords,
        jd_keywords=jd_keywords,
    )
