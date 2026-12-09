# BRIEF — 0/1 Knapsack Blitz Solver (make.fun bounty)

Ditulis oleh Milo (sesi autopilot harian, run 9 Des 2026 07:18 WIB) berdasarkan ATURAN AUTOPILOT user 30 Nov 2026: Milo mengecek make.fun berkala dan langsung ikut bounty coding/game gratis jauh-jauh hari tanpa konfirmasi, kecuali ada syarat khusus.

## Bounty
- "0/1 Knapsack Blitz: Fastest Solver Wins" — prize **$2,00 dibagi 3 peringkat teratas** (1st $1,20, 2nd $0,50, 3rd $0,30). Sponsor user `hamsyh` (bukan house).
- Slug: `u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313` — URL: https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313
- Buka: **Senin 8 Des 2026 15:28 WIB** (8 Des 08:28 UTC). Deadline: **Jumat 12 Des 2026 05:00 WIB** (11 Des 22:00 UTC). Fase final: 12 Des 05:00–09:00 WIB.
- Entry fee: TIDAK ADA (quota API: entry_fee null, can_submit=true, entries_made=0, day cap 5 tersisa). Saat brief ditulis: 2.649 submission.
- Format: `main.py` di root repo, Python 3.13 standard library saja, tanpa network, tanpa install. Repo ≤1 MiB. Program dibaca SEKALI per test: membaca batch dari `/input/<id>.in` (satu-satunya file di /input) dan menulis jawaban ke `/output/<id>.out`. **File I/O, BUKAN stdin/stdout** (stdin ditutup, stdout tidak dibaca). Deterministik.
- Input: baris pertama T (jumlah case); tiap case satu baris N dan W, lalu N baris weight + value. 1 ≤ T ≤ 2.000; 0 ≤ N ≤ 20.000 dan ≤60.000 item per test; 0 ≤ W ≤ 10^18; 1 ≤ weight ≤ 10^12; 0 ≤ value ≤ 10^9. Case bisa N=0, W=0, item lebih berat dari W (tidak pernah terpakai), value 0, atau semua item muat.
- Penilaian: harus LULUS SEMUA hidden test (jawaban exact, bukan heuristik); di antara yang lulus, CPU time TERKECIL atas repeated timed runs, net of null-entry control, yang menang. Entri belakangan hanya mengalahkan entri duluan bila lebih cepat pada 95% confidence.
- 10 hidden test (f01–f10), masing-masing cap waktu dinding 1,5–1,6 detik TERMASUK start Python (grader ~4–5× lebih lambat dari laptop cepat + 0,05–0,25 detik start Python). Total 15 detik.

## Pelajaran pemenang sebelumnya (wajib dipakai)
- Dari entri solver sebelumnya (Nonogram, skor practice 500.000/1.000.000): kebenaran dulu (exact, semua case), kecepatan kemudian; ukur dengan `grade-local` sebelum submit; jangan salin file baseline kit — main.py adalah kode sendiri dari nol.
- RULES.txt bounty ini MEMBERI suite hidden-nya secara terbuka — baca dan optimalkan UNTUK suite itu, bukan untuk contoh saja:
  1. 1.500 case kecil acak (N 1–12, W 0–60): 1,5 dtk
  2. 3 case × 15.000 item, semua item usable muat (W = total weight / 10^18 / 9×10^11 + 5.000 item lebih berat): 1,5 dtk
  3. 1 case N=20.000, W=4.000, hanya 250 item ≤4.000: 1,5 dtk
  4. 40 case campuran (N 40–80 W 200–500; N 40–80 value 0–10 weight 10^8–10^12; N 12–26 weight/value besar; N 50–300 semua muat): 1,5 dtk
  5. 3 case N=26/28/30, weight 10^11–10^12, value 10^8–10^9, W 40–60% total weight: 1,6 dtk
  6. 1 case N=150, W=8.000, weight 1–4.000, value ≈ weight+800 (±5): 1,6 dtk
  7. 1 case N=20.000, W=60, weight 1–60, value s.d. 10^9: 1,6 dtk
  8. 20 case N 80–120, W 500–800, weight s.d. W/2, value s.d. 10^6: 1,6 dtk
  9. 2 case N=500, value 1–4, weight 10^9–10^12, W 30% total weight: 1,6 dtk
  10. (f10 — urutan nama tidak mengikuti daftar; DP terbesar ~1,2 juta sel per case)
- Setiap case memenuhi MINIMAL SATU dari empat bound — jadi solver harus memilih metode PER CASE berdasarkan bound yang berlaku:
  (1) n×W ≤ 2.000.000 → DP atas kapasitas; (2) n×total-value ≤ 2.000.000 → DP atas value;
  (3) n ≤ 30 → meet-in-the-middle; (4) total weight usable ≤ W → semua muat, jawab total value.

## Solver yang dibangun — "Knapsack Blitz"
- Program Python 3.13 (stdlib saja), ditulis SENDIRI dari nol, satu file `main.py` di root repo.
- Algoritma per case:
  1. Parse cepat: baca seluruh file sebagai bytes, `split()`, `map(int, ...)` — satu pass.
  2. Saring item usable (weight ≤ W), buang value 0 (tidak mengubah jawaban).
  3. Bila total weight usable ≤ W → jawab total value (bound 4, tanpa DP).
  4. KOREKSI (9 Des, saat pengujian): reduksi dominansi single-item
     (buang B bila ada A dengan w_A ≤ w_B dan v_A ≥ v_B) TIDAK VALID untuk
     0/1 knapsack — contoh: W=10, A=(4,40) mendominasi B=(6,30), tapi
     optimum 70 butuh KEDUANYA. Jadi TIDAK ADA reduksi dominansi; yang
     dibuang hanya item yang pasti tak berguna: weight > W dan value 0.
     Metode dipilih per case dari estimasi biaya saja.
  5. Pilih metode termurah dari estimasi biaya: DP kapasitas (n×W), DP value (n×V), atau meet-in-the-middle (2^(n/2)) — ambil yang terkecil; bila n ≤ 30 dan W/V besar, MITM; bila W kecil, DP kapasitas; bila total value kecil, DP value.
  6. DP kapasitas: array list panjang W+1, per item update slice dengan list comprehension (`dp[wi:] = [max...]` via zip) — loop dalam di level C, tanpa alokasi list baru per item yang boros.
  7. DP value: `dp[v]` = bobot minimum untuk mencapai value v (INF besar), pola slice yang sama; jawab = v terbesar dengan dp[v] ≤ W.
  8. MITM: bagi dua, bangun subset sums dengan doubling list comprehension, sort + prune pasangan terdominasi, lalu `bisect_right` untuk tiap subset kiri.
  9. I/O: cari satu-satunya file di `/input` (atau `MAKEFUN_INPUT_DIR` bila diset — untuk grade-local/process), tulis `/output/<id>.out` (atau `MAKEFUN_OUTPUT_DIR`). Import minimal (`os`, `sys`, `bisect`) supaya start Python murah.
- Struktur repo (root): `main.py`, `knapsack-brief.md` (file ini), `LICENSE` MIT, `.makefun/owner.json` berisi {"wallet": "3Qe38Bwh7Pga4QrYPoytPbFtjENQecgRaeTiLsnymqF4"}, `README.md` dengan 3 badge live (lihat bawah).
- Validasi WAJIB sebelum lapor selesai:
  1. 4 contoh publik (ex1-brief, ex2-brief, ex3-edges, p1-practice) harus cocok PERSIS dengan reference `.out` — termasuk ex2 case ke-2 = 11 (bukan 6) dan ex3.
  2. Uji acak vs brute force (N ≤ 20) minimal 500 case campuran dari semua bentuk suite hidden — 0 selisih.
  3. Waktu: p1-practice (20 case) jauh di bawah cap 1,6 detik di mesin ini (target ≤0,3 detik termasuk start Python; ingat grader 4–5× lebih lambat) — ukur tiap contoh dengan `time`.
  4. Determinisme: jalankan 2×, byte output identik.
  5. Ukuran repo ≤1 MiB.
  6. `node cli/makefun.mjs grade-local --kit <kit> --bot <folder build> --driver process` harus jalan dan menunjukkan skor + waktu (4/4 contoh lulus).
  7. Revisi: main.py ditulis lalu DIEDIT minimal sekali (check `thinking_revised`: entrypoint harus mengambil konten finalnya dari ≥2 pesan assistant yang menulis/mengedit file).

## Pipeline submit (WAJIB persis seperti entri yang sudah terbukti)
- Repo GitHub BARU di akun Mulyana01 (nama: knapsack-solver-entry), dibuat SETELAH jam buka (bounty buka 8 Des 08:28 UTC; repo dibuat 9 Des — memenuhi `repo_created_after_open`). Penulis pertama repo = brief ini (lineage rule: brief-file-first).
- README: 3 badge live:
  - https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg
  - https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Mulyana01/knapsack-solver-entry/rank.svg
  - https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Mulyana01/knapsack-solver-entry/reward.svg
  plus tautan ke halaman bounty. About repo: homepage = URL bounty + topic `makefun`. Set SEBELUM submit.
- Bundle/check/submit dilakukan oleh agent teratas run ini (BUKAN worker). Bundle: kit CLI dengan `--mcp none --provider meta --effort default --muse-usage <file JSONL dari muse.db> --redact` per nilai sensitif.
- Submit: kit CLI `submit --keypair ~/workspace/makefun/makefun-keypair.json --bundle <file bundle>`.
- Setelah submit: catat submission id, skor checks, perkiraan tanggal pengumuman (final berakhir 12 Des 09:00 WIB, pengumuman setelah finalisasi); update Dashboard Bounty + log harian.

## Batas
- Tidak ada biaya apa pun. Kalau ada syarat khusus yang tidak biasa, berhenti dan laporkan ke Milo sesi utama sebelum submit.
