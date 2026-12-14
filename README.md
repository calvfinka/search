# GWM Search — search.gowithdme.com

Mesin pencari statis untuk ekosistem GoWithDME (event, gunung, blog, halaman). Mirip portal pencarian Naver: kolom besar di beranda, saran ketikan, tab kategori, ringkasan jawaban di atas hasil.

## Struktur
```
CNAME                 search.gowithdme.com (GitHub Pages)
index.html            beranda + hasil (satu halaman, rute ?q=...&tab=...)
404.html  robots.txt  manifest.webmanifest  opensearch.xml (bisa ditambah ke browser sebagai mesin cari)
css/search.css        tampilan (tema terang saja)
js/config.js          SATU-SATUNYA tempat sambungan ke gowithdme.com
js/engine.js          muat data, normalisasi, skor, sinonim, toleransi salah ketik, saran
js/answer.js          jawaban AI dari Worker (mode "search") atau ringkasan lokal bila AI mati
js/app.js             UI: rute, tab, paging, saran, pintasan "/"
data/                 cadangan events.json, posts.json + synonyms.json
js/md.js              render Markdown jawaban AI (tabel, daftar, chip sumber [n])
tools/sync.py         salin data dari gowithdme.com
.github/workflows/    sync.yml (tiap 6 jam)
```

## Pasang
1. Buat repo `gowithdme-search`, upload isi folder ini, push ke `main`.
2. Settings > Pages > Deploy from branch `main` / root. Custom domain: `search.gowithdme.com`, centang Enforce HTTPS.
3. Cloudflare > DNS > tambah **CNAME** `search` → `calvfinka.github.io` (ganti dengan akun GitHub pemilik repo), **Proxy status: DNS only** (awan abu-abu) sampai sertifikat HTTPS GitHub terbit; sesudahnya boleh Proxied dengan SSL mode Full.
4. Settings > Actions > General > Workflow permissions: Read and write.

Uji lokal: `python3 -m http.server 8000` lalu buka `http://localhost:8000/`.

## Menyambung data
Event dibaca **langsung dari Supabase situs utama** (`EVENTS_SOURCE: "live"` di `js/config.js`, kunci anon publik yang sama, `status=published`), jadi event baru muncul seketika. Urutan cadangan: Supabase, lalu `https://gowithdme.com/data/events.json`, lalu salinan `data/events.json`. Hasil disimpan 5 menit di sessionStorage. Ubah ke `"static"` untuk menghemat egress Supabase (event baru tertunda sampai ±1 jam).

**Tautan event baru tidak 404:** halaman statis `/id/e/<slug>` baru ada setelah workflow situs utama membangun ulang. Mesin membandingkan slug dengan `events.json` situs utama; event yang belum ada di sana ditautkan ke `gowithdme.com/id/event?e=<slug>` (halaman Event membukanya langsung). Bila `events.json` tidak terjangkau, event yang dibuat < 24 jam lalu diperlakukan sebagai baru.

**Blog** juga dibaca langsung dari Supabase (`blog_posts`, `status=published`), jadi tulisan baru tercari seketika tanpa deploy; bila Supabase gagal, jatuh ke jalur lama di bawah. **Blog** sudah pindah: tautan memakai `BLOG_URL` (`https://blog.gowithdme.com/<kategori>/<slug>`). Daftar tulisan dibaca dari `https://blog.gowithdme.com/index.json` (`BLOG_INDEX_URL`), jadi tulisan baru ikut tercari setelah build blog selesai. Isi lengkap dicocokkan dari `posts.json` situs utama bila ada, kalau tidak dipakai cuplikan indeks. Cadangan lokal: `data/blog-index.json`.

## Cakupan ekosistem
Event, gunung, blog, **artis** (`artists` + `artist_alias`, status aktif), **tempat** (`places`, active), dan halaman layanan (AI, Temp Mail, Blog, Template, Developers, Paling sering manggung) semuanya tercari. Artis, tempat, dan blog dibaca langsung dari Supabase (kunci anon, dijaga RLS), jadi data baru langsung muncul. Panel admin, login, pesan, dan profil sengaja tidak diindeks. Alamat halaman artis diatur di `ARTIST_URL` (`js/config.js`).

## Tampilan
Hanya tema terang (mode gelap dihapus). Token warna, font (Plus Jakarta Sans), logo, header, dan footer disamakan dengan `css/style.css` situs utama. Bila desain situs utama berubah, samakan blok `:root` di `css/search.css`.

## Tab AI (gaya Naver) dan sambungan ke ai.gowithdme.com
Setelah mencari, halaman berubah menjadi hasil dengan tab **AI** (bawaan), Semua, Event, Gunung, Blog, Halaman. Tab AI menampilkan jawaban ringkas (kalimat tebal, tabel, langkah bernomor, chip sumber), kartu Sumber, tombol Salin/Bagikan, saran lanjutan, dan tombol **Lanjutkan di GoWithDME AI** yang membuka `ai.gowithdme.com/?q=...&mode=...` langsung dengan pertanyaan itu.

Search dan AI memakai **satu Worker yang sama** (`dme-ai`, repo `ai`, folder `worker/`). Search mengirim `mode: "search"` beserta hasil teratas dari mesin lokal; Worker hanya menerima tautan `gowithdme.com`, menjawab dari data itu, dan mengembalikan `text` + `sources`. Kunci Groq/Gemini tetap hanya di Secret Cloudflare. Jika Worker mati atau lambat (25 dtk), tab AI otomatis menampilkan ringkasan tabel lokal.

**Urutan pasang:** (1) deploy Worker terbaru dari repo `ai` (`cd worker && bash deploy.sh`) karena origin `search.gowithdme.com` baru ditambahkan di sana; (2) push repo `ai`; (3) push repo `search`. Pengaturan ada di `js/config.js` (`AI_ENDPOINT`, `AI_CHAT_URL`).

## Tahap berikutnya
Komunitas dan ajakan (Supabase, kunci anon saja), halaman `/e/` per kategori, riwayat pencarian, pencarian gambar poster, sitemap, analitik.
