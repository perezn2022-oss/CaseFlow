# ⚖️ CaseFlow

### Smarter intake. Clearer cases. Human-controlled decisions.

CaseFlow helps legal professionals organize client intake, identify missing information, and prepare matters for attorney review.

![Status](https://img.shields.io/badge/Status-Working_Prototype-green)
![Tests](https://img.shields.io/badge/Tests-3%2F3_Passed-brightgreen)
![AI](https://img.shields.io/badge/AI-Enabled_Optional-blue)

**[Live demonstration](https://caseflow-r7gd.onrender.com)** (password-protected; credentials provided privately to instructor). [Implementation evidence](docs/RELEASE_NOTES_2026-12-03.md).

## The Problem

Law firms receive client information through disconnected channels. Missing documents, inconsistent notes, and overlooked follow-up tasks can delay case evaluation.

CaseFlow brings these activities into a structured workflow while keeping attorneys in control of legal decisions.

## Solution Architecture

```mermaid
flowchart TD
    A[Client Intake] --> B[Create Matter]
    B --> C[Register Source Information]
    C --> D[Extract Candidate Facts: OpenAI or Rules]
    D --> E[Human Review and Verification]
    E --> F[Missing Information and Tasks]
    E --> G[Urgent Review Alerts]
    F --> H[Case Summary]
    G --> H
    H --> I[Attorney Decision]
    C -. New Evidence .-> J[Mark Summary Stale]
    E -. Audit .-> K[Activity History]
    I -. Audit .-> K
    style A fill:#dbeafe,color:#172554
    style E fill:#fef3c7,color:#78350f
    style H fill:#dbeafe,color:#172554
    style I fill:#dcfce7,color:#14532d
```

AI mode uses `caseflow/ai_extractor.py`, an OpenAI-backed narrative extractor with a four-field structured schema. The original labeled-text rules remain available when `CASEFLOW_AI_ENABLED` is unset. Both modes produce **Unreviewed** candidate facts with source IDs and evidence spans. Only a human reviewer changes verification status. This is a bounded extraction workflow, not an autonomous legal agent.

## Key Features

- Centralized client matter records
- Source-linked information extraction
- Human verification of candidate facts
- Missing-information identification
- Follow-up task creation
- Urgent review alerts
- Structured case summaries
- Duplicate-source detection
- Activity and decision history
- Attorney-controlled case decisions

## Getting Started

### 1. Download CaseFlow

```bash
git clone https://github.com/perezn2022-oss/CaseFlow.git
cd CaseFlow
```

### 2. Prepare the environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Select extraction mode (optional)

**Default:** deterministic extraction from explicitly labeled `.txt` notes; no API key is needed. For optional live narrative extraction, configure server environment variables privately:

```bash
export CASEFLOW_AI_ENABLED=1
export OPENAI_API_KEY='YOUR_PRIVATE_API_KEY'
# Optional: export OPENAI_MODEL='gpt-5-mini'
```

Do not enter actual secrets into source files, screenshots, or commits. If using live AI, fictional text is sent to an external provider. The model's response is schema-checked and its quoted evidence spans must appear in the original text; accuracy is not guaranteed. An API failure returns HTTP 503 instead of silently substituting fabricated analysis. For baseline tests run with `CASEFLOW_AI_ENABLED=0`.

### 4. Launch the application

```bash
python run.py
```

After starting the application, open http://127.0.0.1:5000 in your browser.

## Operating CaseFlow

1. Create a synthetic client matter.
2. Register a text source containing case information.
3. Inspect the extracted candidate facts.
4. Review and verify information.
5. Identify missing information and create follow-up tasks.
6. Review urgent alerts and generate a case summary.
7. Record an attorney-controlled decision.

The prototype includes dashboard and API-based workflows. Use **fictional data only**. Submit each source **once** and allow time for the model or sleeping host to respond: duplicate-text detection currently warns but does not prevent repeated inserts.

### Hosted demonstration

- URL: https://caseflow-r7gd.onrender.com
- Authentication: HTTP Basic demonstration gate (`caseflow` username); password supplied privately, not stored in GitHub.
- Deployment: Render Gunicorn entry point `hosted:app`; configure `DEMO_PASSWORD`, `OPENAI_API_KEY`, and `CASEFLOW_AI_ENABLED=1` privately as service environment variables.
- Demonstration note: the free host can become inactive; the observed hosted AI path completed successfully for one fictional narrative and four candidate fields. This is not a production uptime or latency claim.
- For grading, follow [the repeatable demonstration path](docs/RELEASE_NOTES_2026-12-03.md).

## Stakeholder Validation

On December 1, 2026, a telephone interview was conducted with attorney Mindy S. Sohn of the Law Office of Mindy S. Sohn, P.A.

The interview identified incomplete information, scattered documents, inconsistent intake notes, missed follow-up responsibilities, and time-sensitive matters as practical challenges.

The attorney identified missing-information flags, urgent alerts, standardized summaries, human verification, and audit records as potentially valuable features. She also cautioned against relying on rule-only extraction or a standalone system without integration. The December 3 live AI adapter addresses narrative extraction, not integration. Interview feedback is from one attorney and is not a formal adoption or usability study.

## Validation Results

| Measurement | Observed Result |
|---|---|
| Automated tests | 3/3 passed |
| Synthetic extraction benchmark | 20/20 expected fields |
| Unexpected extracted candidates | 0 |
| Local HTTP requests | 100/100 successful |
| Average local HTTP response | 1.61 ms |
| 95th percentile response | 1.90 ms |

These results reflect **December 1 deterministic baseline** synthetic-data testing, not AI accuracy or hosted performance. Following AI integration on December 3, 3 regression tests passed in 0.27 s; a live AI extraction test and integrated Flask test returned `HTTP 201` with four expected Unreviewed fields from a fictional narrative. Render deployed commit `fb31041`; the hosted interface showed extracted fields and subsequent human verification. These observations cover **one fictional narrative**, not general model accuracy.

Run automated tests:

```bash
CASEFLOW_AI_ENABLED=0 python -m pytest -q
CASEFLOW_AI_ENABLED=0 python -m tests.benchmark_extraction
# In another terminal start the app, then:
python -m tests.benchmark_performance
```

Additional evidence is available in the [documentation folder](docs/).

## Responsible Design

CaseFlow is an educational prototype.

CaseFlow supports a **real OpenAI-backed extraction mode** and a deterministic fallback testing mode. The AI proposes candidates only; its output must match the structured schema and quote source evidence. The application does not validate the factual truth of every prediction.

Human reviewers retain responsibility for verifying information, and attorneys retain decision authority.

The hosted demonstration has password protection, but internal authorization uses forgeable `X-Actor` and `X-Role` headers; the all-matters list route is not a secure membership boundary. Repeated clicks can create multiple candidate/source records. No production authentication, encrypted storage assurance, conflict screening, OCR or legal compliance review is claimed. Never enter confidential client information or real medical records.

## Future Development

- Secure authentication and authorization
- PDF and scanned-document processing
- Conflict-of-interest screening
- Attorney-confirmed deadline alerts
- Medical treatment timelines
- Existing case management system integration
- Independent evaluation of language-model accuracy, errors and latency
- Prevent repeated submissions with idempotency keys and disabled buttons

## License

See the [LICENSE](LICENSE) file.

## Contact

**Nicolas Perez**

Florida Atlantic University

CEN 4010 - Principles of Software Engineering

Fall 2026

[GitHub Profile](https://github.com/perezn2022-oss)

For project feedback, please use the repository's Issues section.
