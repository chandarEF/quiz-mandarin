import sqlite3
import os
import json
import random
import string

print("=" * 60)
print("🗄️  MEMBUAT ULANG DATABASE QUIZ.DB")
print("=" * 60)

# Hapus database lama jika ada
if os.path.exists('quiz.db'):
    backup_name = f'quiz_backup_{random.randint(1000,9999)}.db'
    os.rename('quiz.db', backup_name)
    print(f"📦 Database lama dibackup sebagai: {backup_name}")

# Buat koneksi database baru
conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()
print("✅ File quiz.db baru dibuat")

# ============= 1. TABEL PAKET QUIZ =============
cursor.execute('''
    CREATE TABLE paket_quiz (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_paket TEXT NOT NULL,
        deskripsi TEXT,
        waktu INTEGER DEFAULT 60,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        is_active BOOLEAN DEFAULT 1
    )
''')
print("✅ Tabel paket_quiz dibuat")

# ============= 2. TABEL STUDENTS (SISWA) =============
cursor.execute('''
    CREATE TABLE students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        class TEXT NOT NULL,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        is_active BOOLEAN DEFAULT 1
    )
''')
print("✅ Tabel students dibuat (dengan is_active)")

# ============= 3. TABEL TEACHERS (GURU) =============
cursor.execute('''
    CREATE TABLE teachers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        name TEXT NOT NULL,
        email TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')
print("✅ Tabel teachers dibuat (dengan email dan created_at)")

# ============= 4. TABEL QUESTIONS (SOAL) =============
cursor.execute('''
    CREATE TABLE questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paket_id INTEGER DEFAULT 1,
        number INTEGER NOT NULL,
        tipe_soal TEXT NOT NULL DEFAULT 'multiple_choice',
        section TEXT NOT NULL,
        question TEXT NOT NULL,
        options TEXT,
        correct_answer TEXT,
        points INTEGER DEFAULT 10,
        audio_url TEXT,
        image_url TEXT,
        explanation TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (paket_id) REFERENCES paket_quiz (id)
    )
''')
print("✅ Tabel questions dibuat (dengan semua kolom)")

# ============= 5. TABEL HASIL_QUIZ =============
cursor.execute('''
    CREATE TABLE hasil_quiz (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paket_id INTEGER NOT NULL,
        siswa_id TEXT NOT NULL,
        siswa_nama TEXT NOT NULL,
        siswa_kelas TEXT NOT NULL,
        skor INTEGER DEFAULT 0,
        max_skor INTEGER DEFAULT 0,
        persentase REAL DEFAULT 0,
        tanggal TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (paket_id) REFERENCES paket_quiz (id)
    )
''')
print("✅ Tabel hasil_quiz dibuat")

# ============= 6. TABEL JAWABAN_SISWA =============
cursor.execute('''
    CREATE TABLE jawaban_siswa (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hasil_id INTEGER NOT NULL,
        soal_id INTEGER NOT NULL,
        jawaban TEXT,
        is_correct BOOLEAN DEFAULT 0,
        points_earned INTEGER DEFAULT 0,
        FOREIGN KEY (hasil_id) REFERENCES hasil_quiz (id) ON DELETE CASCADE,
        FOREIGN KEY (soal_id) REFERENCES questions (id)
    )
''')
print("✅ Tabel jawaban_siswa dibuat")

# ============= 7. TABEL ATTEMPTS (UNTUK SISWA) =============
cursor.execute('''
    CREATE TABLE attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT NOT NULL,
        student_name TEXT NOT NULL,
        class TEXT NOT NULL,
        start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        end_time TIMESTAMP,
        total_score INTEGER DEFAULT 0,
        max_score INTEGER DEFAULT 0,
        percentage REAL DEFAULT 0,
        violations INTEGER DEFAULT 0,
        status TEXT DEFAULT 'in-progress',
        FOREIGN KEY (student_id) REFERENCES students (student_id)
    )
''')
print("✅ Tabel attempts dibuat")

# ============= 8. TABEL ANSWERS =============
cursor.execute('''
    CREATE TABLE answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        attempt_id INTEGER NOT NULL,
        question_id INTEGER NOT NULL,
        student_answer TEXT,
        is_correct BOOLEAN DEFAULT 0,
        points_earned INTEGER DEFAULT 0,
        FOREIGN KEY (attempt_id) REFERENCES attempts (id) ON DELETE CASCADE,
        FOREIGN KEY (question_id) REFERENCES questions (id)
    )
''')
print("✅ Tabel answers dibuat")

# ============= INSERT DATA DEFAULT =============
print("\n📝 Menambahkan data default...")

# Insert teacher default
cursor.execute('''
    INSERT INTO teachers (username, password, name, email)
    VALUES (?, ?, ?, ?)
''', ('admin', 'admin123', 'Administrator', 'admin@quiz.com'))
print("✅ Teacher admin ditambahkan (admin/admin123)")

# Insert contoh paket quiz
paket_contoh = [
    (1, 'UTS Mandarin Kelas X', 'Ujian Tengah Semester - Listening, Reading, Writing', 90),
    (2, 'UAS Mandarin Kelas X', 'Ujian Akhir Semester - Komprehensif', 120),
    (3, 'Quiz Harian 1', 'Vocabulary dan Grammar dasar', 30),
    (4, 'Latihan Listening', 'Soal listening dengan audio', 45),
    (5, 'Paket Writing', 'Latihan menulis hanzi', 60)
]

for p in paket_contoh:
    cursor.execute('''
        INSERT OR IGNORE INTO paket_quiz (id, nama_paket, deskripsi, waktu)
        VALUES (?, ?, ?, ?)
    ''', p)
print(f"✅ {len(paket_contoh)} paket quiz contoh ditambahkan")

# Insert contoh siswa
siswa_contoh = [
    ('S123456', 'Budi Santoso', 'X-A', 'budi123'),
    ('S123457', 'Siti Aminah', 'X-A', 'siti123'),
    ('S123458', 'Ahmad Fauzi', 'X-B', 'ahmad123'),
    ('S123459', 'Dewi Lestari', 'X-B', 'dewi123'),
    ('S123460', 'Rizki Pratama', 'XI-A', 'rizki123'),
    ('S123461', 'Maya Sari', 'XI-A', 'maya123')
]

for s in siswa_contoh:
    cursor.execute('''
        INSERT INTO students (student_id, name, class, password, is_active)
        VALUES (?, ?, ?, ?, 1)
    ''', s)
print(f"✅ {len(siswa_contoh)} siswa contoh ditambahkan")

# Insert contoh soal untuk paket 1 (Multiple Choice)
soal_contoh = [
    (1, 1, 'multiple_choice', 'Listening', 'Apa arti dari "你好"?', 
     json.dumps(['Halo', 'Terima kasih', 'Selamat tinggal', 'Maaf']), 
     json.dumps(0), 10, None, None, None),
    (1, 2, 'multiple_choice', 'Reading', 'Apa arti dari "谢谢"?', 
     json.dumps(['Halo', 'Terima kasih', 'Sama-sama', 'Permisi']), 
     json.dumps(1), 10, None, None, None),
    (1, 3, 'true_false', 'Reading', 'Bahasa Mandarin menggunakan huruf Kanji?', 
     json.dumps([]), json.dumps(True), 10, None, None, None),
    (1, 4, 'multi_select', 'Writing', 'Pilih hanzi yang termasuk angka:', 
     json.dumps(['一 (satu)', '二 (dua)', '人 (orang)', '三 (tiga)']), 
     json.dumps([0,1,3]), 10, None, None, None),
]

for s in soal_contoh:
    cursor.execute('''
        INSERT INTO questions 
        (paket_id, number, tipe_soal, section, question, options, correct_answer, points, audio_url, image_url, explanation)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', s)
print(f"✅ {len(soal_contoh)} soal contoh ditambahkan")

# Insert contoh hasil quiz
hasil_contoh = [
    (1, 'S123456', 'Budi Santoso', 'X-A', 80, 100, 80),
    (1, 'S123457', 'Siti Aminah', 'X-A', 90, 100, 90),
    (2, 'S123458', 'Ahmad Fauzi', 'X-B', 75, 100, 75),
    (1, 'S123459', 'Dewi Lestari', 'X-B', 85, 100, 85),
    (2, 'S123460', 'Rizki Pratama', 'XI-A', 70, 100, 70),
]

for h in hasil_contoh:
    cursor.execute('''
        INSERT INTO hasil_quiz (paket_id, siswa_id, siswa_nama, siswa_kelas, skor, max_skor, persentase)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', h)
print(f"✅ {len(hasil_contoh)} hasil quiz contoh ditambahkan")

conn.commit()

# ============= VERIFIKASI =============
print("\n" + "=" * 60)
print("🔍 VERIFIKASI DATABASE")
print("=" * 60)

# Cek semua tabel
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = cursor.fetchall()
print("\n📋 Daftar tabel:")
for table in tables:
    # Hitung jumlah baris di setiap tabel
    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
    count = cursor.fetchone()[0]
    print(f"   - {table[0]}: {count} baris")

# Tampilkan data guru
cursor.execute("SELECT id, username, name, email FROM teachers")
print("\n👨‍🏫 Data Guru:")
for row in cursor.fetchall():
    print(f"   - {row[1]}: {row[2]} ({row[3] or '-'})")

# Tampilkan data siswa
cursor.execute("SELECT student_id, name, class, is_active FROM students LIMIT 5")
print("\n👥 Data Siswa (5 pertama):")
for row in cursor.fetchall():
    status = "Aktif" if row[3] == 1 else "Nonaktif"
    print(f"   - {row[0]}: {row[1]} ({row[2]}) - {status}")

# Tampilkan data paket
cursor.execute("SELECT id, nama_paket, waktu FROM paket_quiz")
print("\n📦 Data Paket Quiz:")
for row in cursor.fetchall():
    print(f"   - {row[0]}. {row[1]} ({row[2]} menit)")

conn.close()

print("\n" + "=" * 60)
print("✅ DATABASE BERHASIL DIBUAT ULANG!")
print("=" * 60)
print("\n🔑 LOGIN DEFAULT:")
print("   - Guru: admin / admin123")
print("   - Siswa: S123456 / budi123")
print("   - Siswa: S123457 / siti123")
print("=" * 60)