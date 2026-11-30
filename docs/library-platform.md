# Pustaka Digital Linggau AI Studio

Preserve existing Pages URL, canonical URLs, verification files, old release assets and all three existing editions. Public site remains static. Rename only with an approved URL migration plan.

## Publication contract
- data/books.json: published eBooks, stable ID, metadata, three cover paths and EPUB internal cover path. New records use generated=true, buku-ID.html and baca-ID.html. Both PDF and EPUB must exist. Existing custom pages remain curated.
- data/resources.json: approved free classes, videos, templates, apps, documents, audio and products; approved HTTPS hosts or existing local files. Keep Classroom behind registration.
- data/guides.json: approved static guides. Never place draft/private content or credentials in public Git.
- edisi-pengembangan/manifest.json: exact SHA-256 values for each published PDF/EPUB. Preserve historic files. Update manifest with new approved editions.

Run node tools/publish-library.cjs to generate all-collections page, catalog JSON, homepage fallback, sitemap, RSS and new book pages. Run --check and tests before PR merge. No direct production mutation from CMS. No new fake materials.

## Next gates
Private CMS (seven tabs: koleksi, kategori, aset, edisi, pengaturan, publikasi, audit_log), reviewed metadata export, separate app repos/deployments, optimized reader images and EPUB sizes, versioned releases and analytics, domain migration and repository rules. Not yet live CMS sync. No draft manuscripts or secrets in the public repository. Current historic URLs/counters stay unchanged. Lighthouse 90+ is a target, not an assumed result.

## Private CMS integration
Seven operational tabs in the existing curatorial register: koleksi, kategori, aset, edisi, pengaturan, publikasi, audit_log. Source tab names and exact headers are enforced by tools/export-cms.cjs. The older curation tabs remain intact. No private register ID or credentials are stored in the public repository.

A bound Apps Script candidate is in tools/cms-preview.gs (not installed). It only creates a private review snapshot. Export via tools/export-cms.cjs PRIVATE_SNAPSHOT.json OUTPUT_DIRECTORY YYYY-MM-DD. Only whitelisted fields from PUBLISHED/APPROVED/APPROVED rows are emitted. The exporter rejects disappearance of an existing published title and changes to existing book URLs or the existing class registration link. Review generated JSON and binary checksums, build archives, run publication generator and full CI in an explicit publication PR. Raw private snapshots must never be committed. Sync OFF until owner configures the workflow; no live Sheets API dependency.

## Editorial contract
Use reader-facing descriptions grounded in the actual book or article. Do not use unexplained fictional character or business names, internal editorial notes, unsupported promises, or statements of access not verified. Keep the registry, active edition manifest, detail metadata, home fallback, catalog and RSS consistent; guide titles must match the article. Fictional teaching examples in the actual books are explicitly marked as illustrations. Editorial copy changes do not alter the approved PDF/EPUB bytes or historical hashes.
