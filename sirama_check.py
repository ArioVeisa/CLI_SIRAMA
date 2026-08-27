#!/usr/bin/env python3
import http.client
import json
import os
import shutil
import sys
import time
import webbrowser
import urllib.error
import urllib.request

BASE = "https://service-v2.telkomuniversity.ac.id"
FILTER = f"{BASE}/filter/api/read"
READ = f"{BASE}/read/api/read"
RETRIES, RETRY_DELAY = 12, 5

VALIDATORS = [
    ("Status akademik", "d5766829095ade253c73f309124ec702n2132344"),
    ("Masa registrasi", "72dd3bc271f69392b925b361d271eb64ab7e4958"),
    ("Status mahasiswa", "a6db0f6084d6c9fc1a0740c59cca57825c4319a8"),
    ("Blacklist", "3c9b8ff762ec635607855bc9a14e38a597e4919c"),
    ("Tunggakan", "f6049d9d4f71288abedab503697796379caa789a"),
    ("Kesiapan mahasiswa 1", "3c83350e499ad3d61e02c80eca2ee4278b81004d"),
    ("Kesiapan mahasiswa 2", "d2bbe8157b363ea85c1fbd8be8a6770bf932f8b3"),
    ("Kesiapan mahasiswa 3", "59ed6acb0baaedc928fc9fc51c5d5f5d89ef2073"),
    ("Masa studi", "ef7d4fbf457d8d29c447cafef40f61888d09c88e"),
    ("Status PJJ", "2fc483c7928ee193080689f3f2f7cc03233e91a8"),
    ("Syarat registrasi", "22f9984b76f6887e5c1d32c67b6d7fc27d91bcdd"),
    ("Aktivitas registrasi", "ff2166880963e2186809adf163ac9dac7cb6811e"),
]

RESET, BOLD, BLUE, GREEN, RED, DIM = "\033[0m", "\033[1m", "\033[38;5;39m", "\033[38;5;42m", "\033[38;5;196m", "\033[2m"


def request(url, token, method="GET", data=None):
    headers = {"Accept": "application/json", "Authorization": f"Bearer {token}", "Origin": "https://sirama.telkomuniversity.ac.id", "Referer": "https://sirama.telkomuniversity.ac.id/"}
    if data is not None:
        data = urllib.parse.urlencode(data).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=180) as res:
            return res.status, res.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8", "replace")


def get_json(url, token):
    status, body = request(url, token)
    return status, json.loads(body) if status == 200 else body


def until_ok(name, url, token):
    print(f"\n{BOLD}{BLUE}===== {name.upper()} ====={RESET}")
    for attempt in range(1, RETRIES + 1):
        try:
            status, body = request(url, token)
            if status == 200:
                print(f"{GREEN}{BOLD}[OK]{RESET} HTTP 200")
                return True
            print(f"{RED}[GAGAL]{RESET} HTTP {status}: {body[:160]}")
        except (urllib.error.URLError, TimeoutError, http.client.RemoteDisconnected) as err:
            print(f"{RED}[GAGAL]{RESET} {err}")
        if attempt < RETRIES:
            print(f"{DIM}Ulang {RETRY_DELAY} detik lagi ({attempt}/{RETRIES})...{RESET}")
            time.sleep(RETRY_DELAY)
    return False


def print_courses(title, courses):
    width = max(80, shutil.get_terminal_size((120, 24)).columns)
    name_width = max(20, width - 57)
    print(f"\n{BOLD}{BLUE}{'─' * width}{RESET}")
    print(f"{BOLD}{BLUE}  {title.upper()}  •  {len(courses)} KELAS{RESET}")
    print(f"{BOLD}{BLUE}{'─' * width}{RESET}")
    print(f"{BOLD}NO  KODE        NAMA{' ' * max(1, name_width - 4)}KELAS              SKS  SISA  JENIS{RESET}")
    print("─" * width)
    for index, course in enumerate(courses):
        left = course.get("remaining_reservation", course.get("remaining_quota", "-"))
        name = course.get("subject_name", "-")
        kind = course.get("color", "-")
        print(f"{index:02}  {course.get('subject_code', '-'):<11} {name[:name_width]:<{name_width}} {course.get('class', '-'):<18} {course.get('credit', '-')!s:>3}  {left!s:>4}  {kind}")
    print("─" * width)


def preview_courses(selected):
    total = sum(course.get("credit", 0) for course in selected)
    print_courses(f"MK terpilih — {total} SKS", selected)


def confirm(action, course):
    print(f"{BOLD}{action}:{RESET} {course['subject_code']} — {course['subject_name']} ({course['class']})")
    return input("Lanjut? [y/N]: ").strip().lower() == "y"

def add_course(token, nim, course):
    if not confirm("Tambah MK", course): return
    status, body = request(f"{BASE}/trans/api/transaction/20f11ee4d4672f5dbf3b219c96b33c50f630819b", token, "POST", {"studentid": nim, "courseid": course["courseid"]})
    print(f"{GREEN if status == 200 else RED}[{'OK' if status == 200 else 'GAGAL'}]{RESET} HTTP {status}: {body[:300]}")

def delete_course(token, nim, course):
    if not confirm("Hapus MK", course): return
    url = f"{BASE}/trans/api/transaction/05d8af8b7a6a9b1a1a16be2841ec0152c8e6ec31/{course['registrationid']}/{nim}/1"
    status, body = request(url, token, "DELETE")
    print(f"{GREEN if status == 200 else RED}[{'OK' if status == 200 else 'GAGAL'}]{RESET} HTTP {status}: {body[:300]}")

def course_menu(token, profile):
    nim, program = profile["numberid"], profile["studyprogramid"]
    level = "3"
    while True:
        status, available = get_json(f"{READ}/d6c09f330d8af5c7d63f64d2c251498fbdfed81d/{program}/{level}", token)
        selected_status, selected = get_json(f"{READ}/87ec6ce42c5f860413f696957c33d9f3ee70acf2/", token)
        if status != 200 or selected_status != 200:
            print(f"{RED}Gagal memuat data mata kuliah.{RESET}")
            return
        _, registration = get_json(f"{READ}/7dc8250cfb0ce8cdf2fde9d39c0be1ce45dcf33d/", token)
        editable = registration.get("registration_2_data", {}).get("course_selection") != "SUDAH"
        print_courses(f"MK tersedia tingkat {level}", available)
        print(f"\n{BOLD}Pilih:{RESET} [1] Tingkat 1  [2] Tingkat 2  [3] Tingkat 3  [4] Tingkat 4")
        print("       [p] Preview MK terpilih  [d 0] Detail MK nomor 0  [b] Kembali")
        if editable:
            print(f"{GREEN}[a 0] Tambah MK nomor 0  [x 0] Hapus MK terpilih nomor 0{RESET}")
        else:
            print(f"{RED}{BOLD}WARNING: Lu sudah SIAP REGISTRASI. Tambah/hapus MK tidak bisa.{RESET}")
            print(f"{DIM}Tambah/hapus hanya aktif sebelum Siap Registrasi.{RESET}")
        command = input("[KRS] > ").strip().lower()
        if command in {"b", "back", "q", ""}:
            return
        if command in {"1", "2", "3", "4"}:
            level = command
        elif command in {"p", "preview"}:
            preview_courses(selected)
            input("Enter untuk kembali...")
        elif command.startswith("d ") and command[2:].isdigit() and int(command[2:]) < len(available):
            course = available[int(command[2:])]
            print(f"\n{BOLD}{course['subject_code']} — {course['subject_name']}{RESET}")
            print(json.dumps(course, ensure_ascii=False, indent=2))
            input("Enter untuk kembali...")
        elif editable and command.startswith("a ") and command[2:].isdigit() and int(command[2:]) < len(available):
            add_course(token, nim, available[int(command[2:])])
        elif editable and command.startswith("x ") and command[2:].isdigit() and int(command[2:]) < len(selected):
            delete_course(token, nim, selected[int(command[2:])])
        else:
            print(f"{RED}Gunakan 1-4, p, d <nomor>, a <nomor>, x <nomor>, atau b.{RESET}")


def ready_registration(token, profile):
    nim = profile["numberid"]
    _, registration = get_json(f"{READ}/7dc8250cfb0ce8cdf2fde9d39c0be1ce45dcf33d/", token)
    if registration.get("registration_2_data", {}).get("course_selection") == "SUDAH":
        print(f"{RED}Sudah Siap Registrasi. Tidak ada aksi yang dikirim.{RESET}")
        return
    _, selected = get_json(f"{READ}/87ec6ce42c5f860413f696957c33d9f3ee70acf2/", token)
    preview_courses(selected)
    print(f"{RED}{BOLD}Aksi ini mengunci pilihan MK dan mengajukan KRS ke dosen wali.{RESET}")
    if input("Ketik SIAP untuk mengunci pilihan MK: ").strip() != "SIAP":
        print("Dibatalkan.")
        return
    url = f"{BASE}/trans/api/transaction/6d27fa7697cf55942e60e4cb2fe775ec3c0d6279/{nim}"
    status, body = request(url, token, "PUT")
    print(f"{GREEN if status == 200 else RED}[{'OK' if status == 200 else 'GAGAL'}]{RESET} HTTP {status}: {body[:300]}")
    if status == 200:
        check_url = f"{FILTER}/753c920736288c946f9d646408d1d5a5a04afced/"
        check_status, check_body = request(check_url, token)
        print(f"Status proses: HTTP {check_status}  {check_body[:500]}")

def status_menu(token, nim):
    status, data = get_json(f"{READ}/7dc8250cfb0ce8cdf2fde9d39c0be1ce45dcf33d/", token)
    if status == 200:
        print(f"\n{BOLD}{BLUE}===== STATUS REGISTRASI ====={RESET}")
        print(f"Tahap II       : {data.get('registration_2', '-')}")
        print(f"Pilihan MK     : {data.get('registration_2_data', {}).get('course_selection', '-')}")
        print(f"Siap ACC       : {data.get('registration_2_data', {}).get('ready_to_acc', '-')}")
        print(f"KRS disetujui  : {data.get('registration_2_data', {}).get('print_ksm', '-')}")


def menu(token, profile):
    nim = profile["numberid"]
    while True:
        print(f"\n{BOLD}{BLUE}===== MENU REGISTRASI ====={RESET}\n1. Mata kuliah\n2. Status\n3. Arsip KRS\n4. Log proses\n5. Siap Registrasi\n6. Buka Mata Kuliah di web\n0. Keluar")
        choice = input("Pilih: ").strip()
        if choice == "0": return
        if choice == "1": course_menu(token, profile)
        elif choice == "2": status_menu(token, nim)
        elif choice == "3":
            _, data = get_json(f"{READ}/01baa0831e20a25bb2d6f214205a0827bdb99115/{nim}", token)
            print(f"\n{BOLD}Arsip KRS:{RESET}\n{json.dumps(data, ensure_ascii=False, indent=2)}")
        elif choice == "4":
            _, data = get_json(f"{READ}/85fb0ba7cce7c461886fcb695537e09e16fa13e3/{nim}", token)
            print(f"\n{BOLD}Log proses:{RESET}")
            for row in data: print(f"{row['process']:<8} {row.get('subject', '-')}" )
        elif choice == "5":
            ready_registration(token, profile)
        elif choice == "6":
            url = "https://sirama.telkomuniversity.ac.id/registration/courses"
            webbrowser.open(url)
            print(f"Membuka: {url}")


def main():
    token = sys.argv[1] if len(sys.argv) == 2 else os.getenv("SIRAMA_TOKEN")
    if not token:
        print("Token wajib diisi: python3 sirama_check.py <JWT>", file=sys.stderr); return 2
    status, profile = get_json(f"{READ}/issueprofile", token)
    if status != 200: print(f"Profile gagal: {profile}"); return 1
    print(f"{BOLD}{BLUE}╔══════════════════════════════════════════════╗\n║          SIRAMA • CEK REGISTRASI             ║\n╚══════════════════════════════════════════════╝{RESET}")
    print(f"{BOLD}Nama{RESET} : {profile.get('fullname', '-')}\n{BOLD}NIM {RESET} : {profile['numberid']}")
    for name, key in VALIDATORS:
        if not until_ok(name, f"{FILTER}/{key}", token): return 1
    print(f"\n{GREEN}{BOLD}SELESAI — semua validator HTTP 200.{RESET}")
    menu(token, profile)
    return 0


if __name__ == "__main__": raise SystemExit(main())
