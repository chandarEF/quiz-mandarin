import sqlite3
import json

print("=" * 50)
print("🔧 MEMPERBAIKI DATABASE")
print("=" * 50)

# Konek ke database
conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()

# Drop tabel yang lama
cursor.execute("DROP TABLE IF EXISTS questions")
print("✅ Tabel questions dihapus")

# Buat tabel baru dengan struktur yang benar
cursor.execute('''
    CREATE TABLE questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        number INTEGER NOT NULL,
        section TEXT NOT NULL,
        question TEXT NOT NULL,
        options TEXT NOT NULL,
        correct_answer INTEGER NOT NULL,
        points INTEGER DEFAULT 10
    )
''')
print("✅ Tabel questions dibuat ulang")

# Data soal yang benar
soals = [
    (1, 'Listening', 'Apa arti dari "你好"?', 
     json.dumps(['Halo', 'Terima kasih', 'Selamat tinggal', 'Maaf']), 0, 10),
    
    (2, 'Reading', 'Apa arti dari "谢谢"?', 
     json.dumps(['Halo', 'Terima kasih', 'Sama-sama', 'Permisi']), 1, 10),
    
    (3, 'Writing', 'Pilih hanzi yang benar untuk "saya"', 
     json.dumps(['你', '我', '他', '她']), 1, 10),
    
    (4, 'Reading', 'Apa arti dari "学校"?', 
     json.dumps(['Rumah', 'Sekolah', 'Kantor', 'Toko']), 1, 10),
    
    (5, 'Listening', 'Apa arti dari "吃"?', 
     json.dumps(['Makan', 'Minum', 'Tidur', 'Jalan']), 0, 10)
]

# Tambah semua soal
for s in soals:
    cursor.execute('''
        INSERT INTO questions (number, section, question, options, correct_answer, points)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', s)
    print(f"✅ Soal {s[0]} ditambahkan")

conn.commit()

# Cek hasil
cursor.execute("SELECT COUNT(*) FROM questions")
jumlah = cursor.fetchone()[0]
print(f"\n📊 Total soal: {jumlah}")

cursor.execute("SELECT number, section, question FROM questions ORDER BY number")
for row in cursor.fetchall():
    print(f"   {row[0]}. [{row[1]}] {row[2]}")

conn.close()
print("\n" + "=" * 50)
print("✅ DATABASE SELESAI DIPERBAIKI!")
print("=" * 50)
print("📝 Cek di: http://localhost:5000/api/questions")