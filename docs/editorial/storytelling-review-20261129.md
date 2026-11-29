# Storytelling candidate — 29 November 2026

Baseline production: `12b1bec6d4f379def5f19b07e3ddbd4dae5d194c`. Candidate only; preserve Dapur Vibe Coder edition 1 and all public downloads.

| Book | EPUB spine parts | Parts with narrative interventions | New passages | New words | Proof PDF pages |
|---|---:|---:|---:|---:|---:|
| Modal Nekat? | 17 | 11 | 19 | 723 | 28 |
| Tekor | 20 | 14 | 23 | 834 | 31 |
| Dapur Vibe Coder | 36 | 25 | 29 | 1043 | 78 |
| Total | 73 | 50 | 71 | 2600 | 137 |

## Editorial approach
- Modal Nekat?: from readiness and uncertainty to a decision that can be tested; capital buys time, not merely equipment.
- Tekor: from apparently busy stalls to tracing cash, inventory, quality, pricing and process; cash and sales answer different questions.
- Dapur Vibe Coder: from a practical problem to a testable, maintainable product; successful output is not proof of correct behavior.
- Insert tailored hooks, contrasting perspectives, insights and bridges where meaningful; leave cover, title, navigation, references, and purely technical apparatus intact. Existing owner-approved introduction wording remains verbatim.
- No invented personal anecdotes or new numeric business claims. Hypothetical situations are explanatory illustrations.
- This is a narrative enrichment pass, not a full line-by-line rewrite; readability and emotional resonance still require human review.

## Evidence
- [Full spine extraction](https://github.com/cuan74468-ux/buku-pintar-vibe-coder/actions/runs/46233558845) successful.
- First candidate build failed because ZipInfo object metadata was mutated when copying archives; corrected by copying each ZipInfo before writing.
- [Candidate build](https://github.com/cuan74468-ux/buku-pintar-vibe-coder/actions/runs/46234105518) successful; canonical original XHTML remains identical when additions are removed. Unmodified ZIP entries are byte-identical. EPUB spine unchanged, ZIP CRC pass.
- [Candidate files](https://github.com/cuan74468-ux/buku-pintar-vibe-coder/actions/runs/46234105518/artifacts/15298844675): three candidate EPUBs and reflow PDF proofs.
- Local verification compared the full source block inventory against candidate EPUBs: no original extracted blocks lost; 71 unique additional paragraphs, all 71 found in proof PDFs when page footers are excluded. Initial report flags Dapur foreword because a page number splits its passage across pages 6–7; local extraction confirmed both parts.
- Representative proof pages inspected visually, including cover, foreword, chapter and references for each book. Not a complete visual QA; the PDF is a new proof layout, not a final reproduction of original book design. Dapur candidate still carries original edition-1 cover; do not distribute it as a new published edition until edition metadata and cover are reconciled.
- No merge, public deployment or changes to release assets. Next gate: line editing, full visual QA, cross-format reader and release synchronization, explicit owner approval for production.
