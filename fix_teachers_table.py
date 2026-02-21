import sqlite3

print("=" * 60)
print("🔧 MEMPERBAIKI TABEL TEACHERS")
print("=" * 60)

try:
    conn = sqlite3.connect('quiz.db')
    cursor = conn.cursor()
    
    # Cek struktur tabel saat ini
    cursor.execute("PRAGMA table_info(teachers)")
    columns = cursor.fetchall()
    
    print("\n📋 Struktur tabel teachers SAAT INI:")
    if columns:
        for col in columns:
            print(f"   - {col[1]} ({col[2]})")
    else:
        print("   - Tabel teachers belum ada!")
    
    column_names = [col[1] for col in columns]
    
    # Jika tabel belum ada, buat baru
    if not columns:
        print("\n📝 Membuat tabel teachers baru...")
        cursor.execute('''
            CREATE TABLE teachers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                name TEXT NOT NULL,
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        print("✅ Tabel teachers berhasil dibuat!")
        
        # Insert admin default
        cursor.execute('''
            INSERT INTO teachers (username, password, name, email)
            VALUES (?, ?, ?, ?)
        ''', ('admin', 'admin123', 'Administrator', 'admin@quiz.com'))
        print("✅ Admin default ditambahkan")
    
    else:
        # Tambah kolom email jika belum ada
        if 'email' not in column_names:
            print("\n📝 Menambahkan kolom 'email'...")
            cursor.execute("ALTER TABLE teachers ADD COLUMN email TEXT")
            print("✅ Kolom email berhasil ditambahkan!")
        else:
            print("\n✅ Kolom email sudah ada")
        
        # Tambah kolom created_at jika belum ada
        if 'created_at' not in column_names:
            print("📝 Menambahkan kolom 'created_at'...")
            cursor.execute("ALTER TABLE teachers ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
            print("✅ Kolom created_at berhasil ditambahkan!")
        else:
            print("✅ Kolom created_at sudah ada")
    
    # Tampilkan struktur setelah update
    cursor.execute("PRAGMA table_info(teachers)")
    columns = cursor.fetchall()
    
    print("\n📋 Struktur tabel teachers SETELAH update:")
    for col in columns:
        print(f"   - {col[1]} ({col[2]})")
    
    # Update data guru yang ada (set email default jika NULL)
    cursor.execute("UPDATE teachers SET email = '' WHERE email IS NULL")
    print(f"\n✅ {cursor.rowcount} baris diupdate (email = '')")
    
    # Tampilkan data guru
    cursor.execute("SELECT id, username, name, email, created_at FROM teachers")
    guru = cursor.fetchall()
    
    print("\n📋 Data guru saat ini:")
    for g in guru:
        created = g[4] if len(g) > 4 else 'N/A'
        print(f"   - {g[1]}: {g[2]} (email: {g[3] or '-'}) - dibuat: {created}")
    
    conn.commit()
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ PERBAIKAN TABEL TEACHERS SELESAI!")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")