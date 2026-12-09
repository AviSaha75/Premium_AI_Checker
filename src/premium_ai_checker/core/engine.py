"""
Core detection engine that combines all signals.
"""
from typing import List, Optional
from .models import AnalysisResult, SignalResult, ConfidenceLevel, SignalType
from ..signals import analyze_statistical, detect_hidden_characters, analyze_llm_judge


class DetectionEngine:
    """Main detection engine that orchestrates all signals."""

    def __init__(self, min_words_for_stats: int = 200):
        self.min_words_for_stats = min_words_for_stats

    def analyze(
        self,
        text: str,
        use_llm_judge: bool = False,
        llm_api_key: Optional[str] = None,
        llm_model: str = "gpt-4o-mini",
    ) -> AnalysisResult:
        """
        Analyze text using all available signals.
        """
        # Basic text stats
        words = text.split()
        word_count = len(words)
        char_count = len(text)

        # Collect all signals
        signals: List[SignalResult] = []
        all_warnings = []

        # 1. Statistical analysis
        stat_signal = analyze_statistical(text, self.min_words_for_stats)
        signals.append(stat_signal)

        # Collect warnings from statistical (both from signal's warnings list and evidence)
        if stat_signal.warnings:
            all_warnings.extend(stat_signal.warnings)
        # Also check evidence for short-text warnings
        if any("short" in w.lower() for w in stat_signal.evidence):
            if f"Text is short ({len(text.split())} words < {self.min_words_for_stats}). Statistical signals have low confidence." not in all_warnings:
                all_warnings.append(f"Text is short ({len(text.split())} words < {self.min_words_for_stats}). Statistical signals have low confidence.")

        # 2. Artifact detection
        artifact_signal = detect_hidden_characters(text)
        signals.append(artifact_signal)

        # 3. Optional LLM judge
        if use_llm_judge:
            llm_signal = analyze_llm_judge(text, llm_api_key, llm_model)
            signals.append(llm_signal)

        # Calculate overall score (weighted average)
        overall_score = self._calculate_overall_score(signals)

        # Determine overall confidence
        overall_confidence = self._calculate_overall_confidence(signals, word_count)

        # Build metadata
        metadata = {
            "signals_used": [s.name for s in signals],
            "llm_judge_enabled": use_llm_judge,
        }

        return AnalysisResult(
            overall_score=overall_score,
            confidence=overall_confidence,
            signals=signals,
            word_count=word_count,
            char_count=char_count,
            warnings=all_warnings,
            metadata=metadata,
        )

    def _calculate_overall_score(self, signals: List[SignalResult]) -> float:
        """Calculate weighted overall score from all signals."""
        if not signals:
            return 0.0

        # Weights for each signal type
        weights = {
            SignalType.STATISTICAL: 0.50,
            SignalType.ARTIFACT: 0.20,
            SignalType.LLM_JUDGE: 0.30,
        }

        total_weight = 0.0
        weighted_sum = 0.0

        for signal in signals:
            weight = weights.get(signal.signal_type, 0.1)
            # Adjust weight by confidence
            confidence_multiplier = {
                ConfidenceLevel.HIGH: 1.0,
                ConfidenceLevel.MEDIUM: 0.7,
                ConfidenceLevel.LOW: 0.4,
                ConfidenceLevel.INSUFFICIENT: 0.1,
            }.get(signal.confidence, 0.1)

            adjusted_weight = weight * confidence_multiplier
            weighted_sum += signal.score * adjusted_weight
            total_weight += adjusted_weight

        if total_weight == 0:
            return 0.0

        return round(weighted_sum / total_weight, 1)

    def _calculate_overall_confidence(
        self,
        signals: List[SignalResult],
        word_count: int
    ) -> ConfidenceLevel:
        """Determine overall confidence level."""
        if word_count < 50:
            return ConfidenceLevel.INSUFFICIENT

        # Check if any high-confidence signals exist
        has_high = any(s.confidence == ConfidenceLevel.HIGH for s in signals)
        has_medium = any(s.confidence == ConfidenceLevel.MEDIUM for s in signals)
        has_low = any(s.confidence == ConfidenceLevel.LOW for s in signals)
        all_insufficient = all(s.confidence == ConfidenceLevel.INSUFFICIENT for s in signals)

        if all_insufficient:
            return ConfidenceLevel.INSUFFICIENT

        if has_high and word_count >= 200:
            return ConfidenceLevel.HIGH
        elif has_medium and word_count >= 100:
            return ConfidenceLevel.MEDIUM
        elif has_low:
            return ConfidenceLevel.LOW
        else:
            return ConfidenceLevel.INSUFFICIENT