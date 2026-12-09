"""
Tests for the desktop ApiBridge.
"""
import pytest
from premium_ai_checker.desktop.desktop import ApiBridge


class TestApiBridge:
    """Test desktop JS-to-Python API bridge."""

    def test_bridge_analyze_text(self):
        """Test ApiBridge.analyze_text forwards to engine correctly."""
        bridge = ApiBridge()
        text = "This is a sample text for testing the desktop bridge."
        result = bridge.analyze_text(text, use_llm=False)

        assert isinstance(result, dict)
        assert "overall_score" in result
        assert "confidence" in result
        assert "word_count" in result
        assert "signals" in result
        assert result["word_count"] > 0

    def test_bridge_get_version(self):
        """Test ApiBridge.get_version returns version string."""
        bridge = ApiBridge()
        version = bridge.get_version()
        assert isinstance(version, str)
        assert version == "1.0.0"