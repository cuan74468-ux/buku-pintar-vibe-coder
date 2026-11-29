# Penyuntingan integrasi dan validasi latihan — 29 November 2026

Status: naskah kerja, belum terbit. Baseline live 12b1bec6d4f379def5f19b07e3ddbd4dae5d194c; candidate build d20466f462362a322f931de8fe50a2978adc4272; Actions 46241958150 SUCCESS; artifact 15302014605.

| Buku | Kata (body text nodes) | Halaman proof | Blok tambahan termasuk subjudul | Tautan internal PDF |
|---|---:|---:|---:|---:|
| Modal Nekat? | 7497 | 45 | 83 | 14 |
| Tekor | 7735 | 48 | 95 | 18 |
| Dapur Vibe Coder | 16912 | 109 | 163 | 73 |
| Total | 32144 | 202 | 341 | 105 |

Line edits: pengulangan kronologi 2008, pengantar Dapur, konteks iframe dan permintaan ulang, narasi selisih Lebaran; tambah subjudul studi kasus. Penurunan bersih 67 kata dari kandidat sebelumnya adalah penyuntingan redundansi, bukan pengurangan materi substantif. Tiga koreksi teks sumber tercatat di report.json, serta dua koreksi contoh kode (label STATUS TES dan penolakan ID menu ganda). Integritas XML sumber diverifikasi setelah membalik perubahan yang tercatat dan membuang tambahan. Penolakan ID ganda berlaku untuk baris aktif valid yang akan dipublikasikan, setelah trim. Blok kode Apps Script yang direvisi tidak lagi memakai anchor per baris; ini menjelaskan pengurangan jumlah tautan PDF internal dibanding kandidat sebelumnya, bukan bukti hilangnya navigasi bab.

QA: build sukses; tidak ada tambahan yang hilang dari teks proof PDF berdasarkan report; tidak ada blok teks keluar batas halaman atau halaman kosong menurut pemeriksaan lokal. Sampel 12 halaman dirender dan diperiksa visual. Beberapa halaman terakhir masih renggang; desain publikasi final belum selesai. Eksekusi kode Apps Script yang diekstrak dari EPUB pada Node.js menggunakan mock: 17 PASS, termasuk valid, kosong, nonaktif, harga negatif/teks/di luar safe integer, ID/nama kosong, ID duplikat/duplikat setelah trim, trim, respons normal/kosong/header salah/duplikat/konfigurasi hilang/tab hilang. Browser lokal terhalang kebijakan administrator, sehingga tes interaksi katalog pada kandidat ini belum lulus. Tidak ada deployment GAS sungguhan atau pengujian CORS aktual.

Pemeriksaan sumber resmi terpilih, 29 Nov 2026 (bukan legal audit menyeluruh):
- WHO Five Keys: https://www.who.int/activities/promoting-safe-food-handling/five-key-to-safer-food
- BI SI APIK: https://www.bi.go.id/id/umkm/siapik/Pages/default.aspx
- BI MDR: https://www.bi.go.id/id/publikasi/ruang-media/cerita-bi/Pages/mdr-qris.aspx
- BPOM frozen-food distinction: https://www.pom.go.id/penjelasan-publik/penjelasan-badan-pom-ri-tentang-ketentuan-perizinan-pangan-olahan-yang-disimpan-beku ; https://pmpupo.pom.go.id/layanan
- BPJPH PP 40/2026: https://bpjph.halal.go.id/read/penyesuaian-penahapan-kewajiban-sertifikasi-halal-diatur-dalam-pp-40-tahun-2026-begini-rinciannya
- DJP PP 20/2026: https://www.pajak.go.id/id/artikel/era-baru-pph-final-umkm-bentuk-nyata-insentif-tepat-sasaran
- GitHub Pages restrictions: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- Vercel Hobby noncommercial: https://vercel.com/docs/plans/hobby
- GAS quotas and execution identity: https://developers.google.com/apps-script/guides/services/quotas ; https://developers.google.com/apps-script/guides/web
- PostgreSQL transaction isolation: https://www.postgresql.org/docs/current/transaction-iso.html

Existing cautionary passages consistent with selected sources. Verify applicable business-specific obligations and provider policies again at publication. This review is not a determination of compliance for any live project.

Hold publication. Next gates: complete narrative/line review beyond selected edits, strengthen uneven chapters, final typesetting, full page and EPUB reader/browser QA, confirm author approval and edition metadata. Preserve Dapur edition 1, do not merge or deploy.
