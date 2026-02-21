import sqlite3

print("=" * 50)
print("🔄 MENGUPDATE DATABASE - TABEL PAKET QUIZ")
print("=" * 50)

conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()

# Buat tabel paket_quiz
cursor.execute('''
    CREATE TABLE IF NOT EXISTS paket_quiz (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_paket TEXT NOT NULL,
        deskripsi TEXT,
        waktu INTEGER DEFAULT 60,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        is_active BOOLEAN DEFAULT 1
    )
''')
print("✅ Tabel paket_quiz dibuat")

# Tambah kolom paket_id ke tabel questions (jika belum ada)
try:
    cursor.execute('ALTER TABLE questions ADD COLUMN paket_id INTEGER DEFAULT 1')
    print("✅ Kolom paket_id ditambahkan ke tabel questions")
except:
    print("ℹ️ Kolom paket_id sudah ada")

# Buat tabel hasil_quiz (untuk menyimpan nilai)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS hasil_quiz (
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

# Insert contoh paket
paket_contoh = [
    ('UTS Mandarin Kelas X', 'Ujian Tengah Semester - Kelas X', 90),
    ('UAS Mandarin Kelas X', 'Ujian Akhir Semester - Kelas X', 120),
    ('Quiz Harian 1', 'Vocabulary sehari-hari', 30),
    ('Latihan Listening', 'Soal listening dasar', 45)
]

for paket in paket_contoh:
    cursor.execute('''
        INSERT OR IGNORE INTO paket_quiz (nama_paket, deskripsi, waktu)
        VALUES (?, ?, ?)
    ''', paket)
    print(f"✅ Paket '{paket[0]}' ditambahkan")

conn.commit()
conn.close()

print("\n" + "=" * 50)
print("✅ UPDATE DATABASE SELESAI!")
print("=" * 50)