# CLI SIRAMA

CLI ringan buat melihat alur validasi registrasi dan data KRS akun SIRAMA sendiri.

## Fitur

- Cek validator registrasi berurutan.
- Retry error server sementara, maksimal 12 kali dengan jeda 5 detik.
- Lihat status registrasi, arsip KRS, dan log proses.
- Lihat daftar mata kuliah per tingkat dalam tabel terminal.
- Preview mata kuliah terpilih dan total SKS.
- Buka halaman Mata Kuliah SIRAMA di browser.
- Tambah atau hapus mata kuliah sebelum status **Siap Registrasi**.
- Ajukan **Siap Registrasi** setelah konfirmasi eksplisit.

## Tampilan

![Tabel mata kuliah dan status lock](assets/course-menu.png)

## Kebutuhan

- Python 3.10+.
- Akun SIRAMA aktif.
- Tidak perlu install package tambahan.

## Ambil token login

SIRAMA memakai JWT bearer dari `localStorage`, bukan cookie utama.

1. Login ke [SIRAMA](https://sirama.telkomuniversity.ac.id/).
2. Tekan `F12` untuk membuka DevTools.
3. Buka tab **Console**.
4. Jalankan:

   ```js
   copy(JSON.parse(localStorage.getItem("token")).token)
   ```

5. Token tersalin ke clipboard.
6. Jangan kirim token ke chat, jangan commit ke Git, dan jangan simpan di source code.

Kalau muncul error atau token kadaluarsa, logout lalu login ulang untuk token baru.

## Cara pakai

Clone repository:

```bash
git clone https://github.com/ArioVeisa/CLI_SIRAMA.git
cd CLI_SIRAMA
```

Jalankan dengan token dari langkah sebelumnya:

```bash
python3 sirama_check.py 'PASTE_TOKEN_DI_SINI'
```

Token sebagai argumen bisa masuk ke shell history. Hapus command terakhir setelah selesai:

```bash
history -d $((HISTCMD-1))
```

## Menu

```text
1. Mata kuliah
2. Status
3. Arsip KRS
4. Log proses
5. Siap Registrasi
6. Buka Mata Kuliah di web
0. Keluar
```

### Mata kuliah

```text
1 / 2 / 3 / 4  Pilih tingkat
p                Preview mata kuliah terpilih + total SKS
d 0              Detail mata kuliah nomor 0
b                Kembali ke menu utama
```

Jika status belum **Siap Registrasi**, perintah tambahan muncul:

```text
a 0              Tambah mata kuliah tersedia nomor 0
x 0              Hapus mata kuliah terpilih nomor 0
```

Setiap tambah/hapus meminta konfirmasi `y` sebelum request dikirim. Saat status sudah **Siap Registrasi**, CLI menampilkan warning dan menyembunyikan perintah edit.

### Siap Registrasi

Menu `5` menampilkan preview MK terpilih, lalu meminta teks konfirmasi persis:

```text
Ketik SIAP untuk mengunci pilihan MK: SIAP
```

Setelah itu CLI mengirim `PUT` Siap Registrasi dan mengecek status proses. Aksi ini mengunci pilihan MK dan mengajukan KRS ke dosen wali. Jika status sudah Siap Registrasi, tidak ada request dikirim.

Menu `6` membuka:

```text
https://sirama.telkomuniversity.ac.id/registration/courses
```

## Catatan

- `HTTP 200` berarti endpoint validator merespons sukses. Isi respons tetap menentukan status akademik/registrasi.
- Saat backend sementara bermasalah, CLI ulang tahap sama setiap 5 detik, maksimal 12 kali. Tahap berikutnya tidak dipanggil sebelum tahap sekarang sukses.
- Setelah status **Siap Registrasi**, pilihan MK biasanya dikunci sampai dosen wali membuka revisi.
- Token adalah kredensial akun. Jangan unggah, bagikan, atau memasukkannya ke issue/log publik.
