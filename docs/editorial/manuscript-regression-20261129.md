# Editorial regression finding — 29 November 2026

Owner concern: revisions are becoming thinner and less substantive. Do not publish PR #18 candidate as final.

Historical source comparison (same counting method: whitespace-separated text in EPUB body, including tables/code):
| Book | Earliest repository version | Live at 12b1bec | Change |
|---|---:|---:|---:|
| Modal Nekat? | 3382 | 3236 | -146 |
| Tekor | 3485 | 3341 | -144 |
| Dapur Vibe Coder | 10460 | 9708 | -752 |

Historical refs: culinary books 63485e967df7e269242ca9a6827133d3a8874af8 (28 Nov); original Buku Pintar Vibe Coder c8c4a7a9f092c6103f7b191c36a082e59c26e2bd (5 Nov). Dapur selected narrative blocks declined from 9749 to 8095, despite increase in spine parts from 27 to 36. Candidate #18 adds 2600 words across three books without losing baseline blocks, but fails substantive enrichment criterion. Counts depend on extraction and are not evidence of quality on their own.

Evidence: https://github.com/cuan74468-ux/buku-pintar-vibe-coder/actions/runs/46234663322 ; full comparison artifact 15298499665.

## Correction gates
1. Recover original manuscript material as reference; compare propositions, worked examples, limitations and experience per topic, not merely headings.
2. Restore or improve historical detail, especially Dapur's economics/free-tier and commercial use, client handover, extended personal experiences, evidence/status register, and detailed audit checklists. Historical experience claims retain date/context and must not be silently upgraded to current facts.
3. Enrich culinary books with labeled illustrative cases, diagnostic decision trees, worked numbers, tradeoffs, actionable methods and linked chapter-level narrative. No fabricated biography, metrics or claims.
4. Author a complete substantive edition, not additive hooks alone. Preserve owner-approved intros, original source provenance, and first published Dapur release.
5. Require chapter-level before/after content inventory, numeric verification, cross-format QA and owner review. Never impose word count alone as quality threshold.
6. Hold main and public release; PR #18 remains draft. Candidate PDFs are proofs, not final design.
