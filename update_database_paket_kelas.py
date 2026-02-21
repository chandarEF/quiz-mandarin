import sqlite3

print("=" * 60)
print("🔧 UPDATE DATABASE - FITUR PAKET PER KELAS")
print("=" * 60)

conn = sqlite3.connect('quiz.db')
cursor = conn.cursor()

# 1. Cek dan tambah kolom akses_kelas ke tabel paket_quiz
try:
    cursor.execute('''
        ALTER TABLE paket_quiz 
        ADD COLUMN akses_kelas TEXT DEFAULT 'semua'
    ''')
    print("✅ Kolom 'akses_kelas' berhasil ditambahkan ke tabel paket_quiz")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e) or "already exists" in str(e):
        print("⚠️ Kolom 'akses_kelas' sudah ada")
    else:
        print(f"❌ Error: {e}")

# 2. Buat tabel paket_kelas untuk relasi many-to-many
cursor.execute('''
    CREATE TABLE IF NOT EXISTS paket_kelas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paket_id INTEGER NOT NULL,
        kelas TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (paket_id) REFERENCES paket_quiz (id) ON DELETE CASCADE,
        UNIQUE(paket_id, kelas)
    )
''')
print("✅ Tabel 'paket_kelas' berhasil dibuat")

# 3. Set default value untuk paket yang sudah ada
cursor.execute('''
    UPDATE paket_quiz SET akses_kelas = 'semua' WHERE akses_kelas IS NULL
''')
print(f"✅ {cursor.rowcount} paket diupdate dengan akses default 'semua'")

# 4. Tampilkan daftar tabel untuk verifikasi
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = cursor.fetchall()
print("\n📋 Daftar tabel setelah update:")
for table in tables:
    # Hitung jumlah baris di setiap tabel
    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
    count = cursor.fetchone()[0]
    print(f"   - {table[0]}: {count} baris")

# 5. Tampilkan struktur tabel paket_quiz
cursor.execute("PRAGMA table_info(paket_quiz)")
columns = cursor.fetchall()
print("\n📋 Struktur tabel paket_quiz:")
for col in columns:
    print(f"   - {col[1]} ({col[2]})")

conn.commit()
conn.close()

print("\n" + "=" * 60)
print("✅ UPDATE DATABASE SELESAI!")
print("=" * 60)
print("\n📌 Fitur baru yang ditambahkan:")
print("   • Kolom 'akses_kelas' di tabel paket_quiz")
print("   • Tabel 'paket_kelas' untuk relasi many-to-many")
print("=" * 60)