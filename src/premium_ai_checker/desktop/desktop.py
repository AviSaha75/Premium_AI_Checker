"""
Desktop wrapper for Premium AI Checker using pywebview.
Wraps the existing DetectionEngine without duplicating scoring logic.
"""
import threading
import os
import sys

import webview

from ..core.engine import DetectionEngine
from ..core.models import AnalysisResult


class ApiBridge:
    """
    Bridge between the web frontend and the Python scoring engine.
    All scoring logic lives in DetectionEngine — this class only forwards
    requests and serializes results.
    """

    def __init__(self):
        self.engine = DetectionEngine(min_words_for_stats=200)

    def analyze_text(self, text: str, use_llm: bool = False) -> dict:
        """
        Run the full analysis pipeline on the given text.
        Returns a JSON-serializable dict for the frontend.
        """
        result: AnalysisResult = self.engine.analyze(
            text,
            use_llm_judge=use_llm,
        )
        return result.to_dict()

    def get_version(self) -> str:
        """Return the application version."""
        from .. import __version__
        return __version__


def launch_desktop(
    debug: bool = False,
    width: int = 1280,
    height: int = 800,
):
    """
    Launch the Premium AI Checker desktop application.
    Opens a native window (pywebview) wrapping the local HTML UI.
    """
    api = ApiBridge()

    # Resolve path to the HTML file bundled inside the package
    html_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "static",
        "index.html",
    )

    window = webview.create_window(
        title="Premium AI Checker",
        url=html_path,
        js_api=api,
        width=width,
        height=height,
        resizable=True,
        min_size=(900, 600),
        text_select=True,
    )

    # Expose helper on window for convenience (optional)
    webview.start(debug=debug)