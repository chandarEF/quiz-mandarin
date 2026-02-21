import sqlite3
import json

print("=" * 50)
print("🔍 CEK ISI DATABASE")
print("=" * 50)

try:
    # Konek ke database
    conn = sqlite3.connect('quiz.db')
    cursor = conn.cursor()
    
    # Cek tabel yang ada
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print("\n📋 TABEL YANG ADA:")
    if tables:
        for table in tables:
            print(f"   - {table[0]}")
    else:
        print("   ❌ Tidak ada tabel")
    
    # Cek isi tabel questions
    cursor.execute("SELECT * FROM questions;")
    questions = cursor.fetchall()
    
    print("\n📝 DATA SOAL:")
    if questions:
        print(f"   Total: {len(questions)} soal\n")
        for q in questions:
            print(f"   ID: {q[0]}")
            print(f"   Nomor: {q[1]}")
            print(f"   Section: {q[2]}")
            print(f"   Soal: {q[3]}")
            print(f"   Options: {q[4]}")
            print(f"   Jawaban: {q[5]}")
            print(f"   Poin: {q[6]}")
            print("-" * 30)
    else:
        print("   ❌ Tabel questions kosong")
    
    conn.close()
    
except Exception as e:
    print(f"❌ ERROR: {e}")

print("=" * 50)