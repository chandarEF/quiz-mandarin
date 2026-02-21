import sqlite3
import json

print("🚀 MEMULAI TAMBAH SOAL...")

# Konek ke database
conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()

# Buat tabel questions jika belum ada
cursor.execute('''
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        number INTEGER NOT NULL UNIQUE,
        section TEXT NOT NULL,
        question TEXT NOT NULL,
        options TEXT,
        correct_answer TEXT,
        points INTEGER DEFAULT 10
    )
''')
print("✅ Tabel questions siap")

# Hapus data lama
cursor.execute("DELETE FROM questions")
print("✅ Data lama dihapus")

# Tambah soal 1
options = json.dumps(['Halo', 'Terima kasih', 'Selamat tinggal', 'Maaf'])
cursor.execute('''
    INSERT INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (1, 'Listening', 'Apa arti dari "你好"?', options, json.dumps(0), 10))
print("✅ Soal 1 ditambahkan")

# Tambah soal 2
options = json.dumps(['Halo', 'Terima kasih', 'Sama-sama', 'Permisi'])
cursor.execute('''
    INSERT INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (2, 'Reading', 'Apa arti dari "谢谢"?', options, json.dumps(1), 10))
print("✅ Soal 2 ditambahkan")

# Tambah soal 3
options = json.dumps(['你', '我', '他', '她'])
cursor.execute('''
    INSERT INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (3, 'Writing', 'Pilih hanzi yang benar untuk "saya"', options, json.dumps(1), 10))
print("✅ Soal 3 ditambahkan")

conn.commit()
conn.close()

print("\n" + "=" * 50)
print("🎉 3 SOAL BERHASIL DITAMBAHKAN!")
print("=" * 50)
print("📝 Cek di: http://localhost:5000/api/questions")