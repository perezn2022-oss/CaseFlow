# CaseFlow — AI-Assisted Matter Intake and Review

CEN 4010 | Florida Atlantic University | Nicolas Perez | Fall 2026

## Purpose
A **synthetic-data educational prototype** for source-first personal-injury intake. CaseFlow captures a matter, accepts labeled text, proposes candidate facts, flags urgent keywords, supports authorized human review, records audit events, and reserves representation decisions for attorneys. This is **not** a legal product and must not process real client records.

## Architecture
Modular Flask application with SQLite persistence. HTTP intake → matter/source store → deterministic candidate extraction adapter → human review → summary/task/escalation → attorney decision; state changes append audit events. The deterministic extractor is an offline, replaceable *AI-adapter simulation*, **not a real LLM**. This is a deliberate limitation: it demonstrates the control boundaries but does not substantiate claims of generative AI inference. No OCR, production authentication, MFA, TLS, encryption-at-rest, deployment, or true file upload is implemented.

## Setup and run
Requires Python 3.10+. From repository root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000. The browser demo uses the `demo-intake` synthetic identity. Run tests with `python -m pytest -q`.

## API demonstration
```bash
curl -s -X POST http://127.0.0.1:5000/api/matters -H 'Content-Type: application/json' -H 'X-Actor: demo-intake' -d '{"client":"Jordan Example","channel":"phone"}'
# Substitute returned MATTER_ID below
curl -s -X POST http://127.0.0.1:5000/api/matters/MATTER_ID/sources -H 'Content-Type: application/json' -H 'X-Actor: demo-intake' -d '{"filename":"note.txt","text":"Incident date: 2026-08-12\nHearing tomorrow"}'
curl -s http://127.0.0.1:5000/api/matters/MATTER_ID -H 'X-Actor: demo-intake'
# For review, POST /api/candidates/CANDIDATE_ID/review with X-Role: paralegal, X-Actor: demo-intake and {"action":"accept"}.
# For decisions, POST /api/matters/MATTER_ID/decision with X-Role: attorney, X-Actor: lawyer and {"decision":"defer"}.
```

## Security boundaries and limitations
Role and actor are **client-supplied HTTP headers**, so they are suitable only for testing role-logic, not secure authentication. The attorney role can read all matters in this prototype. No real user accounts or production isolation exist. The extractor uses explicit labels rather than a model; unsupported documents are rejected. Conflict comparisons, source version dependency tracking, true file bytes, audit immutability, actual AI inference, performance benchmarks and full FR-01–18 coverage remain incomplete. Do not expose the server publicly. Do not enter real client information.

## Tests and evidence
`tests/test_caseflow.py` covers intake, candidate lifecycle, attorney-only decision check, duplicate hash warning, stale summaries, missing insurer, matter-owner isolation and unsupported formats. See `docs/TRACEABILITY.md` for a frank implementation map. Report actual test results only after executing the suite.

## AI assistance
AI assisted with drafting implementation and documentation. The developer must inspect the code, reproduce tests, verify outputs, and document corrections before submission. No stakeholder interview is claimed.
