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
