"""
Core data models for the Premium AI Checker.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any


class ConfidenceLevel(Enum):
    """Confidence levels for detection results."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INSUFFICIENT = "insufficient"


class SignalType(Enum):
    """Types of detection signals."""
    STATISTICAL = "statistical"
    ARTIFACT = "artifact"
    LLM_JUDGE = "llm_judge"


@dataclass
class SignalResult:
    """Result from a single detection signal."""
    signal_type: SignalType
    name: str
    score: float  # 0-100, higher = more likely AI
    confidence: ConfidenceLevel
    evidence: List[str] = field(default_factory=list)
    details: Dict[str, Any] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)


@dataclass
class AnalysisResult:
    """Complete analysis result."""
    overall_score: float  # 0-100
    confidence: ConfidenceLevel
    signals: List[SignalResult]
    word_count: int
    char_count: int
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON output."""
        return {
            "overall_score": round(self.overall_score, 1),
            "confidence": self.confidence.value,
            "word_count": self.word_count,
            "char_count": self.char_count,
            "warnings": self.warnings,
            "signals": [
                {
                    "type": s.signal_type.value,
                    "name": s.name,
                    "score": round(s.score, 1),
                    "confidence": s.confidence.value,
                    "evidence": s.evidence,
                    "details": s.details,
                }
                for s in self.signals
            ],
            "metadata": self.metadata,
        }