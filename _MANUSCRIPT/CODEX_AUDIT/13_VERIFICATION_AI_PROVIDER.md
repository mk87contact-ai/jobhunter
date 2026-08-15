# Target 3 — Gemini/Groq Provider Drift

**Verdict: CONFIRMED** — High confidence.

| Trace | Verified behavior |
|---|---|
| Config | `AI_PROVIDER` defaults to `gemini`; Gemini key/model settings exist. |
| Entry point | `main.py` accepts a Gemini configuration; unknown providers fail early. |
| Scorer | `scorer.py` supports only exact `groq`; Gemini returns `fallback_analysis`. |
| Persist | Fallback is valid score 0 / `Poor Fit`; `main.py` validates and inserts it as a normal record. |

Gemini can therefore be configured and accepted but is never called. Invalid unknown providers are not silently accepted; configured Gemini is the defective accepted case. README says Groq, while a legacy analysis document says Groq/Gemini.

**Affected files:** `config.py`, `main.py`, `scorer.py`, `README.md`, `ANALIZA_EKSPERCKA.md`, `requirements.txt`.

**Root cause / impact:** provider configuration and implementation drift produces permanent misleading poor-fit records.

**Recommended fix:** implement Gemini or remove/disable it consistently; fail before any writes for unsupported provider; distinguish fallback from normal score.

**Regression test:** mocked Groq/Gemini/invalid/unset provider matrix, asserting unsupported configuration has zero DB writes.

