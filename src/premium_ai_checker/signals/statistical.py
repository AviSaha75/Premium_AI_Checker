"""
Statistical and stylometric analysis signals.
"""
import re
import math
from collections import Counter
from typing import List, Dict, Any
from ..core.models import SignalResult, SignalType, ConfidenceLevel


# Common transition/filler phrases that LLMs tend to overuse
TRANSITION_PHRASES = [
    "furthermore", "moreover", "additionally", "consequently", "therefore",
    "however", "nevertheless", "nonetheless", "meanwhile", "subsequently",
    "in conclusion", "to summarize", "in summary", "overall", "generally",
    "specifically", "particularly", "notably", "importantly", "interestingly",
    "it is worth noting", "it should be noted", "it is important to note",
    "crucially", "significantly", "fundamentally", "essentially", "basically",
    "in essence", "at its core", "ultimately", "in the end",
    "as a result", "as such", "accordingly", "hence", "thus",
]

FILLER_PHRASES = [
    "in order to", "so as to", "for the purpose of", "with regard to",
    "in terms of", "with respect to", "as far as", "as well as",
    "along with", "together with", "in addition to", "apart from",
]


def calculate_type_token_ratio(text: str) -> float:
    """Calculate type-token ratio (vocabulary richness)."""
    words = re.findall(r'\b\w+\b', text.lower())
    if not words:
        return 0.0
    unique_words = set(words)
    return len(unique_words) / len(words)


def calculate_adjusted_ttr(text: str) -> float:
    """Calculate type-token ratio adjusted for text length (Guiraud's Root TTR)."""
    words = re.findall(r'\b\w+\b', text.lower())
    if not words:
        return 0.0
    unique_words = set(words)
    return len(unique_words) / math.sqrt(len(words))


def analyze_sentence_lengths(text: str) -> Dict[str, float]:
    """Analyze sentence length statistics."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return {"mean": 0, "std": 0, "burstiness": 0, "count": 0}

    lengths = [len(s.split()) for s in sentences]
    mean_len = sum(lengths) / len(lengths)

    if len(lengths) > 1:
        variance = sum((l - mean_len) ** 2 for l in lengths) / (len(lengths) - 1)
        std_len = math.sqrt(variance)
    else:
        std_len = 0.0

    burstiness = 0.0
    if std_len + mean_len > 0:
        burstiness = (std_len - mean_len) / (std_len + mean_len)

    return {
        "mean": mean_len,
        "std": std_len,
        "burstiness": burstiness,
        "count": len(sentences),
    }


def count_transition_filler_phrases(text: str) -> Dict[str, int]:
    """Count occurrences of transition and filler phrases."""
    text_lower = text.lower()
    transition_count = sum(text_lower.count(phrase) for phrase in TRANSITION_PHRASES)
    filler_count = sum(text_lower.count(phrase) for phrase in FILLER_PHRASES)
    return {
        "transition_phrases": transition_count,
        "filler_phrases": filler_count,
        "total": transition_count + filler_count,
    }


def calculate_repetition_score(text: str) -> float:
    """Calculate lexical repetition score (0-100)."""
    words = re.findall(r'\b\w+\b', text.lower())
    if len(words) < 10:
        return 0.0

    word_freq = Counter(words)
    repeated = sum(1 for count in word_freq.values() if count > 1)
    repetition_rate = repeated / len(word_freq) if word_freq else 0
    return min(repetition_rate * 150, 100)


def analyze_statistical(text: str, min_words: int = 200) -> SignalResult:
    """Perform statistical/stylometric analysis on text."""
    words = re.findall(r'\b\w+\b', text)
    word_count = len(words)

    evidence = []
    details = {}
    warnings = []

    if word_count == 0:
        return SignalResult(
            signal_type=SignalType.STATISTICAL,
            name="Statistical/Stylometric Analysis",
            score=0.0,
            confidence=ConfidenceLevel.INSUFFICIENT,
            evidence=["Text is empty"],
            details={"sentence_stats": {"mean": 0, "std": 0, "burstiness": 0, "count": 0}, "ttr": 0.0, "adjusted_ttr": 0.0, "phrase_counts": {"transition_phrases": 0, "filler_phrases": 0, "total": 0}, "repetition_score": 0.0},
        )

    if word_count < min_words:
        warnings.append(f"Text is short ({word_count} words < {min_words}). Statistical signals have low confidence.")
        evidence.append(f"Text is short ({word_count} words < {min_words}). Statistical signals have low confidence.")

    sent_stats = analyze_sentence_lengths(text)
    details["sentence_stats"] = sent_stats

    burstiness = sent_stats["burstiness"]
    burstiness_score = max(0, min(100, (0.5 - burstiness) * 200))

    ttr = calculate_type_token_ratio(text)
    adjusted_ttr = calculate_adjusted_ttr(text)
    details["ttr"] = ttr
    details["adjusted_ttr"] = adjusted_ttr

    ttr_score = max(0, min(100, (0.55 - ttr) * 200)) if ttr < 0.55 else 0

    phrase_counts = count_transition_filler_phrases(text)
    details["phrase_counts"] = phrase_counts

    total_phrases = phrase_counts["total"]
    phrase_rate = total_phrases / max(word_count / 100, 1)
    phrase_score = min(phrase_rate * 10, 100)

    repetition_score = calculate_repetition_score(text)
    details["repetition_score"] = repetition_score

    weights = {
        "burstiness": 0.30,
        "ttr": 0.20,
        "phrases": 0.25,
        "repetition": 0.25,
    }

    combined_score = (
        weights["burstiness"] * burstiness_score +
        weights["ttr"] * ttr_score +
        weights["phrases"] * phrase_score +
        weights["repetition"] * repetition_score
    )

    if burstiness_score > 50:
        evidence.append(f"Low sentence length variation (burstiness={burstiness:.2f}) suggests AI-like consistency")
    if ttr_score > 50:
        evidence.append(f"Low vocabulary richness (TTR={ttr:.3f}) suggests limited lexical diversity")
    if phrase_score > 50:
        evidence.append(f"High transition/filler phrase rate ({phrase_rate:.1f} per 100 words)")
    if repetition_score > 50:
        evidence.append(f"High lexical repetition score ({repetition_score:.1f})")

    if not evidence:
        evidence.append("Statistical patterns consistent with human writing")

    if word_count < min_words:
        confidence = ConfidenceLevel.INSUFFICIENT
    elif word_count < 500:
        confidence = ConfidenceLevel.LOW
    elif word_count < 1000:
        confidence = ConfidenceLevel.MEDIUM
    else:
        confidence = ConfidenceLevel.HIGH

    return SignalResult(
        signal_type=SignalType.STATISTICAL,
        name="Statistical/Stylometric Analysis",
        score=round(combined_score, 1),
        confidence=confidence,
        evidence=evidence,
        details=details,
    )