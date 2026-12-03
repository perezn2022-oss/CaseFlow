# CaseFlow AI-enabled demo — December 3, 2026

**Project:** Nicolas Perez, CEN 4010, FAU. **Repository:** https://github.com/perezn2022-oss/CaseFlow. **Live demo:** https://caseflow-r7gd.onrender.com (demo password supplied privately).

## How to run

Clone, create a Python virtual environment, install `requirements.txt`, then run `python run.py` and visit http://127.0.0.1:5000. Default mode uses deterministic extraction of explicitly labeled .txt notes. To enable actual OpenAI extraction, privately set `CASEFLOW_AI_ENABLED=1` and `OPENAI_API_KEY` (optional `OPENAI_MODEL=gpt-5-mini`). Hosted version uses `hosted:app` and a separate `DEMO_PASSWORD` for HTTP Basic access. Never commit keys.

## Demonstration

Create a fictional matter. Paste this narrative **once**, then select Add and Analyze:

> Jordan Smith was involved in a car accident on November 15, 2026. Medical expenses total $5,200. Jordan received physical therapy. An urgent callback was requested.

The live AI extracts client, incident date, amount and treatment as **Unreviewed** candidates associated with text evidence. Human reviewers can approve/reject; the urgent keyword triggers review but is not a computed legal deadline. Additional API workflows support tasks, summaries, audit and attorney decisions.

## Verified evidence and its scope

- Dec 1 baseline: three automated tests passed (0.36 s); 20/20 values across 10 *labeled synthetic* notes; 100/100 local HTTP responses, mean 1.61 ms and P95 1.90 ms. These do **not** benchmark live AI, hosted speed or real-world accuracy.
- Dec 3: actual OpenAI API returned four fields from one fictional unlabeled paragraph; integrated Flask API returned HTTP 201 with four Unreviewed candidates; three regression tests passed (0.27 s).
- Render deployed commit `fb31041`; browser showed AI-extracted candidates and some changed to Verified after reviewer actions.
- Dec 1 telephone interview: attorney Mindy S. Sohn described scattered intake records, missing facts, inconsistent notes and follow-up needs, and potential value in alerts, summaries and human verification. This is one qualitative interview, not a usability study.

## Architecture and constraints

Flask/SQLite workflow with OpenAI Pydantic structured outputs and verbatim source-span/value checks, plus deterministic baseline mode. Review and attorney decision authority remain human-controlled. AI errors return HTTP 503. Not a production legal system.

**Known limitations:** HTTP Basic access protects the demo entrance, but internal X-Role/X-Actor headers are forgeable, and the list-matters route has no per-user membership filtering; use fictional information only. Duplicate source checks report hashes but repeated clicks still insert multiple source/candidate rows and can consume credits. No PDF/OCR processing, secure user accounts, conflict-of-interest screening, verified deadline computation, external system integration or demonstrated real-world AI accuracy. Hosted free tier may sleep.

See [traceability](TRACEABILITY.md) for individual requirement status and the original benchmark outputs in this directory.
