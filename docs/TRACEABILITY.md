# Traceability and limitations

| Requirement | Status | Evidence |
|---|---|---|
| FR-01 create/reopen matter | Partial | POST/GET matter; basic fields |
| FR-02 source registration | Partial | Text-based source metadata; not binary upload |
| FR-03 category | Not implemented | No classification |
| FR-04 extraction | Partial | OpenAI narrative extraction via structured schema and exact text spans when enabled; regex baseline remains; one hosted narrative demonstrated |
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
| FR-17 validation | Partial | Pydantic parsed OpenAI response; type whitelist and verbatim span/value validation; limited evaluation |
| FR-18 dismiss alert | Not implemented | Optional requirement |

**Security:** NFR-01–04 and 15 are not production-grade. Hosted HTTPS and HTTP Basic demo password are present, but internal role headers can be forged, all-matters listing lacks ownership filtering, no MFA or encryption-at-rest assurance is documented. Use fictional data only.

## Validation evidence

- Extraction: 10 synthetic documents, 20/20 expected fields, 100% exact-match recall, zero unexpected candidates.
- Performance: 100/100 successful local HTTP requests, 1.61 ms average, 1.90 ms P95.
- Results: extraction_results.txt and performance_results.txt.
- Limitations: labeled synthetic text only; HTTP timing excludes browser rendering.

**Completed stakeholder discovery:** On December 1, 2026, Nicolas Perez interviewed attorney Mindy S. Sohn by telephone. She discussed fragmented intake information, missing records, inconsistent notes, missed follow-ups and the importance of attorney-led decisions. This is qualitative feedback from one practitioner, not formal usability testing.

**AI-enabled evidence (December 3, 2026):** The OpenAI API returned four candidate facts from an unstructured fictional note; the integrated Flask route returned HTTP 201 with four Unreviewed candidates. Three preexisting tests passed in 0.27 s after integration. Render deployed commit `fb31041`, and the hosted interface displayed AI-extracted candidate facts with some subsequently Verified following human review. This single-case check does not establish general model accuracy.

**Important observation:** Repeated clicks on the hosted Add and Analyze control generated duplicate source and candidate rows. SHA-256 comparison currently reports duplicate warnings but does not prevent insertion. Model calls may incur charges. Future work: disable repeat submission while pending and add server-side idempotency.

**Outstanding evidence:** Broad AI accuracy and failure-mode evaluations, independent human usability review, browser-level performance, and production-grade privacy/security review.
