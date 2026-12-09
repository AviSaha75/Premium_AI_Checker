"""
Tests for statistical signal analysis.
"""
import pytest
from premium_ai_checker.signals.statistical import (
    analyze_statistical,
    calculate_type_token_ratio,
    calculate_adjusted_ttr,
    analyze_sentence_lengths,
    count_transition_filler_phrases,
    calculate_repetition_score,
)
from premium_ai_checker.core.models import ConfidenceLevel


class TestStatisticalSignals:
    """Test statistical analysis functions."""

    def test_type_token_ratio(self):
        """Test TTR calculation."""
        # Simple text with repeated words
        text = "the cat the cat the cat"
        ttr = calculate_type_token_ratio(text)
        assert ttr == 2 / 6  # "the", "cat" / 6 words

        # Unique words
        text = "one two three four five"
        ttr = calculate_type_token_ratio(text)
        assert ttr == 1.0

    def test_adjusted_ttr(self):
        """Test adjusted TTR (Guiraud's Root TTR)."""
        text = "the cat the cat the cat"
        adj_ttr = calculate_adjusted_ttr(text)
        expected = 2 / (6 ** 0.5)
        assert abs(adj_ttr - expected) < 0.001

    def test_sentence_lengths(self):
        """Test sentence length analysis."""
        text = "Short. Medium length sentence. This is a much longer sentence with many words in it."
        stats = analyze_sentence_lengths(text)
        assert stats["count"] == 3
        assert stats["mean"] > 0
        assert stats["std"] >= 0
        assert -1 <= stats["burstiness"] <= 1

    def test_transition_filler_phrases(self):
        """Test transition/filler phrase counting."""
        text = "Furthermore, moreover, in conclusion. In order to test."
        counts = count_transition_filler_phrases(text)
        assert counts["transition_phrases"] >= 3  # furthermore, moreover, in conclusion
        assert counts["filler_phrases"] >= 1  # in order to
        assert counts["total"] >= 4

    def test_repetition_score(self):
        """Test repetition score calculation."""
        # High repetition
        text = "the the the the the the the the the the"
        score = calculate_repetition_score(text)
        assert score > 50

        # Low repetition
        text = "one two three four five six seven eight nine ten"
        score = calculate_repetition_score(text)
        assert score == 0

    def test_analyze_statistical_short_text(self):
        """Test statistical analysis with short text warning."""
        text = "This is a very short text."
        result = analyze_statistical(text, min_words=200)
        assert result.confidence.value == "insufficient"
        assert len(result.evidence) > 0
        assert any("short" in e.lower() for e in result.evidence) or result.score == 0

    def test_analyze_statistical_ai_like(self):
        """Test statistical analysis on AI-like text."""
        # AI-like text: consistent sentence lengths, many transitions
        text = ("Furthermore, this is a test sentence. Moreover, this is another test sentence. "
                "Additionally, this is a third test sentence. Consequently, this is a fourth test sentence. "
                "Therefore, this is a fifth test sentence. However, this is a sixth test sentence. "
                "In conclusion, this is the final test sentence.")
        result = analyze_statistical(text, min_words=50)
        # Should detect patterns
        assert result.signal_type.value == "statistical"
        assert 0 <= result.score <= 100

    def test_analyze_statistical_human_like(self):
        """Test statistical analysis on human-like text."""
        # Human-like text: varied sentence lengths, fewer transitions
        text = ("I went to the store yesterday. It was a beautiful day! "
                "The apples were so fresh and crisp that I couldn't resist buying a whole bag. "
                "On my way home, I saw a neighbor who waved. Small moments like these make life sweet.")
        result = analyze_statistical(text, min_words=50)
        assert result.signal_type.value == "statistical"
        assert 0 <= result.score <= 100


class TestEdgeCases:
    """Test edge cases."""

    def test_empty_text(self):
        """Test with empty text."""
        result = analyze_statistical("", min_words=200)
        assert result.score == 0
        assert result.confidence == ConfidenceLevel.INSUFFICIENT
        assert "empty" in " ".join(result.evidence).lower()

    def test_whitespace_only(self):
        """Test with whitespace only."""
        result = analyze_statistical("   \n\t  ", min_words=200)
        assert result.score == 0
        assert result.confidence == ConfidenceLevel.INSUFFICIENT

    def test_single_word(self):
        """Test with single word."""
        result = analyze_statistical("hello", min_words=200)
        # Single word gets non-zero score due to low burstiness
        assert 0 <= result.score <= 100
        assert result.confidence == ConfidenceLevel.INSUFFICIENT