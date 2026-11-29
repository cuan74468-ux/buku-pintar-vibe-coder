# Developmental editing checkpoint — 29 November 2026

Baseline production commit: 12b1bec6d4f379def5f19b07e3ddbd4dae5d194c. Historical comparison: 46234663322. Candidate build: 46235595389 (success); artifact 15300455054.

| Book | First historical EPUB (full body words) | Live baseline | Candidate | New developmental words | Total added passages incl storytelling | Proof PDF pages |
|---|---:|---:|---:|---:|---:|---:|
| Modal Nekat? | 3382 | 3236 | 5692 | 1733 | 47 | 37 |
| Tekor | 3485 | 3341 | 6014 | 1839 | 57 | 42 |
| Dapur Vibe Coder | 10460 | 9708 | 14854 | 4103 | 108 | 96 |
| Total | 17327 | 16285 | 26560 | 7675 | 212 | 175 |

Full body words use whitespace-separated nonempty EPUB body text nodes, including table/code material. New developmental content spans 47 parts, 141 passages including three subsection headings. Combined narrative + developmental additions span 50 parts, 10275 words. Each substantive main chapter received content; administrative matter remains intact. This checkpoint does not meet the proposed 20k/25k/35k long-term expansion targets, nor claim comprehensive line editing.

## Substantive changes
- Modal: market experiments, runway/working capital, batch yield, channel contribution, location break-even, campaign acquisition cost, food safety readiness, simulated opening and decision worksheet.
- Tekor: variance diagnosis, marginal opening-hour contribution, cash vs profit vs due obligations, stock reconciliation, workflow root causes, quality, menu economics, campaign incrementality, complaints, activity changes and weekly decisions.
- Dapur: historical operational context and limitations from 5 Nov 2026 manuscript; evidence-based AI review, specifications, data flows, access controls, repeat requests, staging/restore, cost and commercial-use assessment, client handover, documented historical untested capabilities, templates. Historical statements retain date/context rather than imply current verification. New financial examples are hypothetical. Existing HTML exercise uses Rp12,000 + Rp15,000 menu prices and Rp39,000 expected total, optional features labeled.

## Verification
- Build verified original canonical XHTML unchanged after removing inserted nodes, unchanged ZIP entries identical, EPUB spine and ZIP integrity intact.
- Independent local extraction: no original extracted blocks lost, 47/57/108 new blocks unique within each book. 211 directly matched in PDF text after excluding page footers; remaining Dapur chapter 9 paragraph confirmed across pages 38–39 (PDF extraction interposed list markers). No empty text-and-image pages detected.
- Visually inspected six representative pages per proof (cover, opening, chapter/technical material and end); this is sampling, not full-page design QA. Proof layout is not final typesetting; some passages need tighter integration, and original cover edition labels remain.
- No public asset replacement or release updates. Keep PR #18 draft; live and first release must remain unchanged pending final author review, line editing, full EPUB/PDF/reader QA, edition metadata and publication approval.

Evidence: https://github.com/cuan74468-ux/buku-pintar-vibe-coder/actions/runs/46235595389 ; https://github.com/cuan74468-ux/buku-pintar-vibe-coder/actions/runs/46235595389/artifacts/15300455054
