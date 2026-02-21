import sqlite3
import json

print("=" * 60)
print("📝 MENGISI DATABASE DENGAN SOAL - VERSI FINAL")
print("=" * 60)

# Konek ke database
conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()

# Buat tabel jika belum ada
cursor.execute('''
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        number INTEGER NOT NULL,
        section TEXT NOT NULL,
        question TEXT NOT NULL,
        options TEXT,
        correct_answer INTEGER,
        points INTEGER DEFAULT 10
    )
''')
print("✅ Tabel questions siap")

# Hapus data lama
cursor.execute("DELETE FROM questions")
print("✅ Data lama dihapus")

# ============= TAMBAH SOAL 1 =============
options1 = json.dumps(['Halo', 'Terima kasih', 'Selamat tinggal', 'Maaf'])
cursor.execute('''
    INSERT INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (1, 'Listening', 'Apa arti dari "你好"?', options1, 0, 10))
print("✅ Soal 1 ditambahkan")

# ============= TAMBAH SOAL 2 =============
options2 = json.dumps(['Halo', 'Terima kasih', 'Sama-sama', 'Permisi'])
cursor.execute('''
    INSERT INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (2, 'Reading', 'Apa arti dari "谢谢"?', options2, 1, 10))
print("✅ Soal 2 ditambahkan")

# ============= TAMBAH SOAL 3 =============
options3 = json.dumps(['你', '我', '他', '她'])
cursor.execute('''
    INSERT INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (3, 'Writing', 'Pilih hanzi yang benar untuk "saya"', options3, 1, 10))
print("✅ Soal 3 ditambahkan")

# Simpan perubahan
conn.commit()

# Cek jumlah soal
cursor.execute("SELECT COUNT(*) FROM questions")
jumlah = cursor.fetchone()[0]
print(f"\n📊 Total soal di database: {jumlah}")

# Tampilkan soal yang sudah ditambahkan
if jumlah > 0:
    cursor.execute("SELECT number, section, question FROM questions ORDER BY number")
    print("\n📋 DAFTAR SOAL:")
    for row in cursor.fetchall():
        print(f"   {row[0]}. [{row[1]}] {row[2]}")
else:
    print("❌ GAGAL: Tidak ada soal tersimpan!")

conn.close()

print("\n" + "=" * 60)
print("✅ PROSES SELESAI!")
print("=" * 60)
print("📝 Langkah berikutnya:")
print("   1. Restart server: python app.py")
print("   2. Buka browser: http://localhost:5000/api/questions")
print("   3. Buka halaman quiz: http://localhost:5000/quiz")