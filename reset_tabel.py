import sqlite3
import json

print("=" * 50)
print("🔄 RESET TABEL QUESTIONS")
print("=" * 50)

conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()

# Drop tabel yang lama
cursor.execute("DROP TABLE IF EXISTS questions")
print("✅ Tabel questions dihapus")

# Buat tabel baru dengan struktur yang benar
cursor.execute('''
    CREATE TABLE questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        number INTEGER NOT NULL UNIQUE,
        section TEXT NOT NULL,
        question TEXT NOT NULL,
        options TEXT,
        correct_answer TEXT,
        points INTEGER DEFAULT 10
    )
''')
print("✅ Tabel questions dibuat ulang")

# Tambah soal 1
options = json.dumps(['Halo', 'Terima kasih', 'Selamat tinggal', 'Maaf'])
cursor.execute('''
    INSERT INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (1, 'Listening', 'Apa arti dari "你好"?', options, json.dumps(0), 10))
print("✅ Soal 1 ditambahkan")

# Soal 2
options = json.dumps(['Halo', 'Terima kasih', 'Sama-sama', 'Permisi'])
cursor.execute('''
    INSERT INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (2, 'Reading', 'Apa arti dari "谢谢"?', options, json.dumps(1), 10))
print("✅ Soal 2 ditambahkan")

# Soal 3
options = json.dumps(['你', '我', '他', '她'])
cursor.execute('''
    INSERT INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (3, 'Writing', 'Pilih hanzi yang benar untuk "saya"', options, json.dumps(1), 10))
print("✅ Soal 3 ditambahkan")

conn.commit()

# Cek hasil
cursor.execute("SELECT COUNT(*) FROM questions")
jumlah = cursor.fetchone()[0]
print(f"\n📊 Total soal: {jumlah}")

cursor.execute("SELECT number, section, question FROM questions")
soals = cursor.fetchall()
print("\n📋 DAFTAR SOAL:")
for s in soals:
    print(f"   {s[0]}. [{s[1]}] {s[2]}")

conn.close()
print("\n" + "=" * 50)
print("✅ SELESAI!")
print("=" * 50)