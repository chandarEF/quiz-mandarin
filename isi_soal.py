import sqlite3
import json

print("=" * 50)
print("📝 MENGISI DATABASE DENGAN SOAL")
print("=" * 50)

# Konek ke database
conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()

# Cek jumlah soal sebelum ditambah
cursor.execute("SELECT COUNT(*) FROM questions")
before = cursor.fetchone()[0]
print(f"📊 Soal sebelum ditambah: {before}")

# Hapus semua soal yang ada (kalau mau replace)
# cursor.execute("DELETE FROM questions")
# print("✅ Data lama dihapus")

# ============= TAMBAH SOAL 1 =============
options = json.dumps(['Halo', 'Terima kasih', 'Selamat tinggal', 'Maaf'])
cursor.execute('''
    INSERT OR IGNORE INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (1, 'Listening', 'Apa arti dari "你好"?', options, json.dumps(0), 10))
print("✅ Soal 1 ditambahkan")

# ============= TAMBAH SOAL 2 =============
options = json.dumps(['Halo', 'Terima kasih', 'Sama-sama', 'Permisi'])
cursor.execute('''
    INSERT OR IGNORE INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (2, 'Reading', 'Apa arti dari "谢谢"?', options, json.dumps(1), 10))
print("✅ Soal 2 ditambahkan")

# ============= TAMBAH SOAL 3 =============
options = json.dumps(['你', '我', '他', '她'])
cursor.execute('''
    INSERT OR IGNORE INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (3, 'Writing', 'Pilih hanzi yang benar untuk "saya"', options, json.dumps(1), 10))
print("✅ Soal 3 ditambahkan")

# ============= TAMBAH SOAL 4 =============
options = json.dumps(['Rumah', 'Sekolah', 'Kantor', 'Toko'])
cursor.execute('''
    INSERT OR IGNORE INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (4, 'Reading', 'Apa arti dari "学校"?', options, json.dumps(1), 10))
print("✅ Soal 4 ditambahkan")

# ============= TAMBAH SOAL 5 =============
options = json.dumps(['Makan', 'Minum', 'Tidur', 'Jalan'])
cursor.execute('''
    INSERT OR IGNORE INTO questions (number, section, question, options, correct_answer, points)
    VALUES (?, ?, ?, ?, ?, ?)
''', (5, 'Listening', 'Apa arti dari "吃"?', options, json.dumps(0), 10))
print("✅ Soal 5 ditambahkan")

conn.commit()

# Cek jumlah soal setelah ditambah
cursor.execute("SELECT COUNT(*) FROM questions")
after = cursor.fetchone()[0]
print(f"📊 Soal setelah ditambah: {after}")

# Tampilkan soal yang sudah ditambah
cursor.execute("SELECT number, section, question FROM questions ORDER BY number")
soals = cursor.fetchall()
print("\n📋 DAFTAR SOAL:")
for s in soals:
    print(f"   {s[0]}. [{s[1]}] {s[2]}")

conn.close()

print("\n" + "=" * 50)
print("🎉 BERHASIL! {} soal di database".format(after))
print("=" * 50)
print("📝 Cek di: http://localhost:5000/api/questions")