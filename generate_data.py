from database import init_database, add_student, delete_all_questions
import sqlite3
import json

def generate_students():
    """Generate data siswa contoh"""
    students = [
        {'name': 'Budi Santoso', 'class': 'X-A'},
        {'name': 'Siti Aminah', 'class': 'X-A'},
        {'name': 'Ahmad Fauzi', 'class': 'X-B'},
        {'name': 'Dewi Lestari', 'class': 'X-B'},
        {'name': 'Rizki Pratama', 'class': 'XI-A'},
        {'name': 'Maya Sari', 'class': 'XI-A'},
    ]
    
    print("\n" + "=" * 60)
    print("📋 DATA SISWA DAN PASSWORD")
    print("=" * 60)
    
    for student in students:
        result = add_student(student['name'], student['class'])
        print(f"\n👤 Nama: {result['name']}")
        print(f"📚 Kelas: {result['class']}")
        print(f"🆔 NIS: {result['student_id']}")
        print(f"🔑 Password: {result['password']}")
        print("-" * 40)

def generate_sample_questions():
    """Generate contoh soal"""
    conn = sqlite3.connect('quiz.db')
    cursor = conn.cursor()
    
    # Hapus soal lama
    cursor.execute('DELETE FROM questions')
    
    # Soal 1
    options = json.dumps(['Halo', 'Terima kasih', 'Selamat tinggal', 'Maaf'])
    cursor.execute('''
        INSERT INTO questions (number, section, question, options, correct_answer, points)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (1, 'Listening', 'Apa arti dari "你好"?', options, json.dumps(0), 10))
    
    # Soal 2
    options = json.dumps(['Halo', 'Terima kasih', 'Sama-sama', 'Permisi'])
    cursor.execute('''
        INSERT INTO questions (number, section, question, options, correct_answer, points)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (2, 'Reading', 'Apa arti dari "谢谢"?', options, json.dumps(1), 10))
    
    # Soal 3
    options = json.dumps(['你', '我', '他', '她'])
    cursor.execute('''
        INSERT INTO questions (number, section, question, options, correct_answer, points)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (3, 'Writing', 'Pilih hanzi yang benar untuk "saya"', options, json.dumps(1), 10))
    
    # Soal 4
    options = json.dumps(['Rumah', 'Sekolah', 'Kantor', 'Toko'])
    cursor.execute('''
        INSERT INTO questions (number, section, question, options, correct_answer, points)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (4, 'Reading', 'Apa arti dari "学校"?', options, json.dumps(1), 10))
    
    # Soal 5
    options = json.dumps(['Makan', 'Minum', 'Tidur', 'Jalan'])
    cursor.execute('''
        INSERT INTO questions (number, section, question, options, correct_answer, points)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (5, 'Listening', 'Apa arti dari "吃"?', options, json.dumps(0), 10))
    
    conn.commit()
    conn.close()
    print("\n✅ 5 contoh soal berhasil ditambahkan!")

if __name__ == '__main__':
    print("🔥 MEMULAI GENERASI DATA...")
    init_database()
    generate_students()
    generate_sample_questions()
    print("\n" + "=" * 60)
    print("✅ SEMUA DATA BERHASIL DIGENERATE!")
    print("=" * 60)
    print("\n📝 CATAT NIS DAN PASSWORD DI ATAS UNTUK LOGIN SISWA")
    print("👨‍🏫 LOGIN GURU: admin / admin123")
    print("=" * 60)