import sqlite3

conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()

# Cek struktur tabel questions
cursor.execute("PRAGMA table_info(questions)")
columns = cursor.fetchall()

print("📋 STRUKTUR TABEL QUESTIONS:")
print("-" * 50)
for col in columns:
    print(f"ID: {col[0]}, Nama: {col[1]}, Tipe: {col[2]}")
print("-" * 50)

conn.close()