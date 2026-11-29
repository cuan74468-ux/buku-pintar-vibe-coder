# Editorial integration checkpoint — 29 November 2026

Draft PR #18. Public baseline 12b1bec6d4f379def5f19b07e3ddbd4dae5d194c. Candidate build e353c7d266c4537294d7021b3aaf2e2b47e61fea; Actions run 46239696812; artifact 15301527295.

## Results
| Book | Live full body words | Candidate full body words | Continuous case words | Edited spine parts | Total added passages | Proof pages | Valid internal links |
|---|---:|---:|---:|---:|---:|---:|---:|
| Modal Nekat? | 3236 | 6615 | 899 | 11/17 | 56 | 41 | 14 |
| Tekor | 3341 | 6949 | 935 | 14/20 | 69 | 44 | 18 |
| Dapur Vibe Coder | 9708 | 16210 | 1356 | 25/36 | 129 | 103 | 107 |
| Total | 16285 | 29774 | 3190 | 50/73 | 254 | 188 | 139 |

Added 42 case passages: 9 Modal, 12 Tekor, 21 Dapur. Revised four overlapping Modal examples into complementary decision methods. Rani and Warung Sore are explicitly fictitious, numbers are worked illustrations; Dapur follows the existing two-menu learning project (12,000 + 12,000 + 15,000 = 39,000), without expanding base scope or claiming unrun tests. All original live XHTML content is retained, with canonical verification after removing additions; unmodified ZIP entries remain byte-identical. Administrative parts are not padded with storytelling.

## QA
- Initial run 46239623934 failed because validation recognized only direct PDF goto annotations, not named destinations. Corrected validator to check both and verify valid page targets. Run 46239696812 succeeded.
- All 254 inserted passages match PDF text after excluding header/footer. No text blocks outside page bounds detected; no blank text-and-image pages in local scan. PDF internal navigation repaired: 139 resolved links. Arithmetic assertions pass. Local render sampled 18 pages (6 per title); some sparse pages remain, and final typesetting requires adjustment.
- Proofs explicitly show NASKAH KERJA — BELUM TERBIT on body pages. Existing cover and EPUB metadata still reflect original published edition; draft files must not be redistributed as final new editions. Original edition identity and assets remain untouched.
- Not a claim of exhaustive literary quality, substantive completion, current regulatory verification, or full browser/reader QA. Historical author experiences remain dated; interviews pending. Proposed long-term expansion targets (20k/25k/35k) have not been met and are not a substitute for substantive depth.

## Author input
See [wawancara-penulis-20261129.md](wawancara-penulis-20261129.md). Begin with first actual experience taking responsibility at Bakso Len, approximate timing, conflict, actions, outcome and reflection. Do not invent dialogue or results. Use anonymized information where necessary.

## Remaining gates
1. Confirm author stories and references, including exact quotes and permission for private archives.
2. Complete substantive editing and line-editing with chapter inventory and source verification; do not use invented facts or pad to word count.
3. Final edition metadata, typography, page composition and full visual/EPUB/reader QA. Validate regulatory, provider and technical references as of release date.
4. Owner reviews complete manuscript and separately authorizes publication; preserve immutable Dapur edition 1.
