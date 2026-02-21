import sqlite3
import json

print("=" * 50)
print("📝 MEMBUAT DATABASE DAN SOAL BARU")
print("=" * 50)

# Buat koneksi database baru (akan otomatis create file)
conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()

# Buat tabel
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
print("✅ Tabel questions dibuat")

# Hapus data lama
cursor.execute("DELETE FROM questions")
print("✅ Data lama dihapus")

# Data soal (format yang benar)
soal_data = [
    (1, 'Listening', 'Apa arti dari "你好"?', 
     json.dumps(['Halo', 'Terima kasih', 'Selamat tinggal', 'Maaf']), 0, 10),
    
    (2, 'Reading', 'Apa arti dari "谢谢"?', 
     json.dumps(['Halo', 'Terima kasih', 'Sama-sama', 'Permisi']), 1, 10),
    
    (3, 'Writing', 'Pilih hanzi yang benar untuk "saya"', 
     json.dumps(['你', '我', '他', '她']), 1, 10)
]

# Masukkan data
for soal in soal_data:
    cursor.execute('''
        INSERT INTO questions (number, section, question, options, correct_answer, points)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', soal)
    print(f"✅ Soal {soal[0]} ditambahkan")

conn.commit()

# Cek hasil
cursor.execute("SELECT * FROM questions")
results = cursor.fetchall()
print(f"\n📊 Total soal di database: {len(results)}")

if results:
    print("\n📋 Daftar Soal:")
    for r in results:
        print(f"   {r[1]}. [{r[2]}] {r[3]}")
else:
    print("❌ GAGAL: Tidak ada soal tersimpan!")

conn.close()
print("\n" + "=" * 50)
print("✅ SELESAI!")