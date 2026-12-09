"""
Signals package for Premium AI Checker.
"""
from .statistical import analyze_statistical
from .artifact import detect_hidden_characters
from .llm_judge import analyze_llm_judge

__all__ = [
    "analyze_statistical",
    "detect_hidden_characters",
    "analyze_llm_judge",
]