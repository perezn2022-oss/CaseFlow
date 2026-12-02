# ⚖️ CaseFlow

### Smarter intake. Clearer cases. Human-controlled decisions.

CaseFlow helps legal professionals organize client intake, identify missing information, and prepare matters for attorney review.

![Status](https://img.shields.io/badge/Status-Working_Prototype-green)
![Tests](https://img.shields.io/badge/Tests-3%2F3_Passed-brightgreen)

## The Problem

Law firms receive client information through disconnected channels. Missing documents, inconsistent notes, and overlooked follow-up tasks can delay case evaluation.

CaseFlow brings these activities into a structured workflow while keeping attorneys in control of legal decisions.

## Solution Architecture

```mermaid
flowchart TD
    A[Client Intake] --> B[Create Matter]
    B --> C[Register Source Information]
    C --> D[Extract Candidate Facts]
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

### 3. Launch the application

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

The prototype includes dashboard and API-based workflows.

## Stakeholder Validation

On December 1, 2026, a telephone interview was conducted with attorney Mindy S. Sohn of the Law Office of Mindy S. Sohn, P.A.

The interview identified incomplete information, scattered documents, inconsistent intake notes, missed follow-up responsibilities, and time-sensitive matters as practical challenges.

The attorney identified missing-information flags, urgent alerts, standardized summaries, human verification, and audit records as potentially valuable features.

## Validation Results

| Measurement | Observed Result |
|---|---|
| Automated tests | 3/3 passed |
| Synthetic extraction benchmark | 20/20 expected fields |
| Unexpected extracted candidates | 0 |
| Local HTTP requests | 100/100 successful |
| Average local HTTP response | 1.61 ms |
| 95th percentile response | 1.90 ms |

These results reflect controlled synthetic-data testing, not production performance.

Run automated tests:

```bash
python -m pytest -q
```

Additional evidence is available in the [documentation folder](docs/).

## Responsible Design

CaseFlow is an educational prototype.

The current extraction component uses deterministic rules to simulate an AI-assisted review workflow. No live language model is integrated.

Human reviewers retain responsibility for verifying information, and attorneys retain decision authority.

Demonstration access controls are not production authentication. Never enter confidential client information or real medical records.

## Future Development

- Secure authentication and authorization
- PDF and scanned-document processing
- Conflict-of-interest screening
- Attorney-confirmed deadline alerts
- Medical treatment timelines
- Existing case management system integration
- Validated language-model extraction

## License

See the [LICENSE](LICENSE) file.

## Contact

**Nicolas Perez**

Florida Atlantic University

CEN 4010 - Principles of Software Engineering

Fall 2026

[GitHub Profile](https://github.com/perezn2022-oss)

For project feedback, please use the repository's Issues section.
