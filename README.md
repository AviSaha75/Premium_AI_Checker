# Premium AI Checker

A multi-signal AI text detector that estimates how likely a passage was machine-generated — never claims certainty. It combines sentence-length burstiness, vocabulary richness, transition-phrase frequency, hidden-character scanning, and an optional LLM-as-a-judge into a 0–100 likelihood score with a confidence level, per-signal breakdowns, and human-readable evidence. Available as a **Python CLI** and a **native desktop app** (pywebview).

🎯 **Try it live now:** clone this repo and run `premium-ai-checker-desktop` (opens its own window — no browser needed), or run `premium-ai-checker check --text "your text"` from the command line. No API key required for the core signals.

![Premium AI Checker desktop interface showing editor panel and 0–100 likelihood meter](docs/screenshot.png)

## Contents

- [Installation](#installation)
- [Usage](#usage)
- [Methodology / How It Works](#methodology--how-it-works)
- [Evaluation & Benchmarking](#evaluation--benchmarking)
- [Limitations & Future Work](#limitations--future-work)
- [Architecture](#architecture)
- [Testing](#testing)
- [Configuration](#configuration)
- [License & Disclaimer](#license--disclaimer)

## Installation

```bash
git clone https://github.com/premium-ai-checker/premium-ai-checker
cd premium-ai-checker
pip install -e .          # core + CLI + desktop app
pip install -e .[dev]     # + test/dev tooling
```

Requires **Python 3.11+**.

## Usage

### Desktop App (native window)

```powershell
# Option A — installed console script (easiest):
premium-ai-checker-desktop

# Option B — Python module:
python -m premium_ai_checker.desktop

# Option C — direct call:
python -c "from premium_ai_checker.desktop import launch_desktop; launch_desktop()"
```

Build a standalone `.exe`:

```powershell
.\build_exe.bat   # output: dist\Premium AI Checker.exe
```

The desktop UI provides: text editor with live word count, drag-and-drop file loading (`.txt`/`.md`), AI/human sample presets, LLM Verification toggle, 0–100 likelihood meter, confidence level, metric breakdowns, highlighted suspicious sentences, and **Copy Summary** / **Export Report** buttons.

### CLI

```bash
# Analyze text directly
premium-ai-checker check --text "Your text here"

# Analyze a file
premium-ai-checker check --file document.txt

# Analyze from stdin (pipe)
cat document.txt | premium-ai-checker check --stdin

# Machine-readable JSON
premium-ai-checker check --text "Your text" --json

# Enable optional LLM judge (requires FREELLM_API_KEY)
premium-ai-checker check --text "Your text" --with-llm
```

### Interpreting Scores

| Overall Score | Interpretation |
|---|---|
| 0–30 | Likely human-written |
| 30–70 | Uncertain / mixed signals |
| 70–100 | Likely AI-generated |

| Confidence | Meaning |
|---|---|
| HIGH | Strong evidence, ≥200 words |
| MEDIUM | Moderate evidence, ≥100 words |
| LOW | Weak evidence or short text |
| INSUFFICIENT | <50 words — no reliable signal |

---

## Methodology / How It Works

Premium AI Checker never trusts a single metric. Three independent signals are computed and combined with **confidence-weighted averaging** — weak signals are down-weighted so they can't dominate the result.

### Signal 1 — Statistical / Stylometric Analysis (~50% weight)

1. **Sentence-length burstiness.** Sentences are split on terminal punctuation; mean, standard deviation, and coefficient of variation are computed. Human writing is *bursty* (short fragments mixed with long sentences). LLM output tends toward uniform lengths → low variance → higher AI score.
2. **Vocabulary richness (type-token ratio).** `TTR = unique_words / total_words`, plus Guiraud's root-adjusted TTR (`unique / √total`) to correct for length. Machine text often recycles a narrower vocabulary.
3. **Transition/filler phrase frequency.** ~40 discourse markers LLMs overuse (`furthermore`, `moreover`, `consequently`, `it is worth noting`, `in conclusion`, …) are counted and normalized per 100 words.
4. **Lexical repetition.** Share of words appearing more than once; heavy repetition is a machine-text tell.

Each sub-metric scores 0–100 (higher = more AI-like), weighted internally (burstiness 30%, TTR 20%, phrases 25%, repetition 25%).

### Signal 2 — Artifact & Hidden-Character Scan (~20% weight)

- **Unusual Unicode whitespace and zero-width characters** (U+200B, U+200C, U+FEFF, line/paragraph separators) that survive copy-paste from chat interfaces.
- **Homoglyphs** — non-Latin script characters (e.g., Cyrillic `а` U+0430) embedded in otherwise ASCII text.
- **LLM markup leftovers** — bracketed citations like `[source: …]` and JSON-like artifacts.

### Signal 3 — Optional LLM-as-a-Judge (~30% weight)

When `--with-llm` is set, text is sent to an OpenAI-compatible endpoint (`FREELLM_API_KEY`) that returns a score, confidence, and evidence in JSON. **Prompt-injection boundary:** analyzed text is fenced as untrusted data with explicit instructions to ignore embedded commands; input is length-capped. The judge is fully optional — the tool works offline without it.

### Signal Combination

Signals are weighted by type and down-weighted by their own confidence (HIGH ×1.0, MEDIUM ×0.7, LOW ×0.4, INSUFFICIENT ×0.1). Overall confidence comes from signal confidence and word count. Inputs under 200 words trigger an explicit short-text warning — the tool reports what it can't measure rather than hiding it.

---

## Evaluation & Benchmarking

The engine (statistical + artifact signals, LLM judge disabled) was run over **40 sample passages** — 20 AI-style (formal, transition-heavy, including one 192-word passage) and 20 human-written (personal narratives, reviews, anecdotes, including one 239-word passage). A passage counts as "detected" if its overall score is at or above the decision threshold. Results below are reproducible by running `benchmark_eval.py` in the repo root.

### Threshold = 15 (best accuracy trade-off found)

| Metric | Value |
|---|---|
| Samples | 40 (20 AI, 20 Human) |
| **Accuracy** | **87.5%** (35/40 correct) |
| True positives (AI caught) | 16 / 20 |
| False negatives (missed AI) | 4 / 20 |
| True negatives (human passed) | 19 / 20 |
| False positives (human flagged) | 1 / 20 |
| **False-positive rate** | **5.0%** |
| Mean AI score | 18.9 |
| Mean human score | 13.6 |

### Threshold = 50 (conservative default)

| Metric | Value |
|---|---|
| **Accuracy** | **52.5%** (21/40 correct) |
| True positives | 1 / 20 |
| False positives | 0 / 20 |
| **False-positive rate** | **0.0%** |

### Honest read

- At the default threshold of 50, detection is conservative — zero false positives but under-detection of short AI snippets (low-confidence signals are down-weighted by design).
- Separation improves with text length; short inputs (<100 words) clump low because statistical signals lack power — the tool warns you instead of guessing.
- **Sample size is small (n=40).** Treat these as directional development results, not production-grade evaluation. A larger held-out corpus across more genres is planned.

---

## Limitations & Future Work

### Known limitations

- **Short inputs (<50 words):** insufficient statistical signal — INSUFFICIENT-confidence warning and low scores, no confident guess.
- **Heavily edited AI drafts** (human-revised, paraphrased, burstiness-injected) can evade statistical detection.
- **Non-native English writing** scores higher on formality/repetition metrics, raising false-positive risk — one reason the tool never claims proof.
- **Formal/technical human prose** (legal, academic, corporate) shares markers with LLM output — most likely false-positive category.
- **English-calibrated heuristics** only; other languages may score unreliably.
- **Modern LLMs** converging toward human-like burstiness erode statistical separability over time.

### Planned improvements

1. **Perplexity-based signal** — offline local small-language-model scorer (no API key) as a fourth signal, complementary to burstiness/TTR.
2. **Larger held-out benchmark** — expand to 200+ passages across genres (student essays, news, fiction, code comments) and publish ROC curves plus per-genre error rates.
3. **Native DOCX/PDF extraction** — drag-and-drop loader currently handles `.txt`/`.md`; add native parsing for `.docx` and `.pdf`.

---

## Architecture

```
src/premium_ai_checker/
├── __main__.py          # CLI entry point
├── core/
│   ├── models.py        # Data models (SignalResult, AnalysisResult)
│   └── engine.py        # DetectionEngine orchestration + score combination
├── signals/
│   ├── statistical.py   # Burstiness, TTR, transition phrases, repetition
│   ├── artifact.py      # Hidden characters, homoglyphs, LLM markup
│   └── llm_judge.py     # Optional LLM-as-a-judge (prompt-injection fenced)
├── cli/
│   └── main.py          # Typer CLI commands (check / version)
└── desktop/
    ├── desktop.py       # pywebview window + ApiBridge (wraps DetectionEngine)
    └── static/
        └── index.html   # Desktop UI (editor, meter, metrics, insights)
```

The desktop app contains **no scoring logic** — `ApiBridge.analyze_text()` forwards directly to `DetectionEngine.analyze()` and serializes the result, so CLI and GUI scores are always identical.

## Testing

```bash
pytest                    # 39 tests: statistical, artifact, engine, CLI, desktop bridge
pytest --cov=premium_ai_checker
python benchmark_eval.py  # reproduce the Evaluation & Benchmarking table
```

## Configuration

| Environment variable | Purpose |
|---|---|
| `FREELLM_API_KEY` | API key for LLM judge (freellmapi-compatible) |
| `FREELLM_API_BASE` | Custom API base URL (default: OpenAI) |
| `OPENAI_API_KEY` | Fallback if `FREELLM_API_KEY` unset |

## License & Disclaimer

MIT License — see LICENSE file.

This tool estimates **likelihood, not authorship**. Results must never be the sole basis for academic-integrity, hiring, or other high-stakes decisions. Always combine with human review and context.