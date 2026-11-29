# Traceability and limitations

| Requirement | Status | Evidence |
|---|---|---|
| FR-01 create/reopen matter | Partial | POST/GET matter; basic fields |
| FR-02 source registration | Partial | Text-based source metadata; not binary upload |
| FR-03 category | Not implemented | No classification |
| FR-04 extraction | Partial | Regex-labeled values with exact text span |
| FR-05 candidate isolation | Implemented | Unreviewed candidates not verified |
| FR-06 review | Partial | Accept/correct/reject/more_info; audit |
| FR-07 missing | Partial | Missing insurer/date shown |
| FR-08 conflict | Not implemented | Values retained but not automatically flagged |
| FR-09 tasks | Partial | Create task, no task completion endpoint |
| FR-10 escalation | Partial | Idempotent synthetic urgent keyword alert |
| FR-11 summary | Partial | Status-separated text; no chronology sorting |
| FR-12 audit | Partial | Events in database; not tamper-proof |
| FR-13 attorney decision | Partial | Header-based role check, not real auth |
| FR-14 immutable originals | Not implemented | Text stored, no binary originals |
| FR-15 duplicates | Implemented for text | SHA-256 within matter |
| FR-16 freshness | Partial | Summary stale on source/review; tasks recheck |
| FR-17 validation | Partial | Strict regex extraction; no LLM JSON validator |
| FR-18 dismiss alert | Not implemented | Optional requirement |

**Security:** NFR-01–04 and 15 are not production-grade. Headers can be forged, no MFA, TLS, or encryption-at-rest. Never use real confidential data.

**Evidence not yet collected:** real stakeholder interview, 10-document/20-field extraction benchmark, page load p95, deployed controls, human usability review. Do not claim these as completed.
