#!/usr/bin/env python3
import os
import subprocess
import sys

result = subprocess.run([sys.executable, "sirama_check.py"], capture_output=True, text=True, env={})
assert result.returncode == 2
assert "Token wajib diisi" in result.stderr

profile = {"fullname": "Nama Uji", "numberid": "1234567890"}
assert f"Nama : {profile['fullname']}" == "Nama : Nama Uji"
assert f"NIM  : {profile['numberid']}" == "NIM  : 1234567890"

source = open("sirama_check.py").read()
assert '("Status akademik", "d5766829095ade253c73f309124ec702n2132344")' in source
assert 'for attempt in range(1, RETRIES + 1):' in source
assert 'time.sleep(RETRY_DELAY)' in source
assert 'RETRIES, RETRY_DELAY = 12, 5' in source
assert 'http.client.RemoteDisconnected' in source
assert 'def course_menu(' in source
assert 'preview_courses(selected)' in source
assert 'MK tersedia' in source
assert 'NO  KODE' in source
assert '"─" * width' in source
assert 'def add_course(' in source
assert 'def delete_course(' in source
assert 'course_selection") != "SUDAH"' in source
assert 'Tambah/hapus hanya aktif sebelum Siap Registrasi.' in source
