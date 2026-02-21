import sqlite3
import json
import os
from datetime import datetime
import random
import string

DB_PATH = 'quiz.db'

def init_database():
    """Inisialisasi database dengan struktur untuk multi-quiz dan tipe soal beragam"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Tabel Students (siswa)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            class TEXT NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Tabel Teachers (guru)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabel Paket Quiz (dengan akses_kelas - default NULL = belum di-assign)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS paket_quiz (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_paket TEXT NOT NULL,
            deskripsi TEXT,
            waktu INTEGER DEFAULT 60,
            akses_kelas TEXT DEFAULT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Tabel Paket Kelas (relasi many-to-many)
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
    
    # Tabel Questions (soal) - dengan paket_id
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paket_id INTEGER DEFAULT 1,
            number INTEGER NOT NULL,
            tipe_soal TEXT NOT NULL DEFAULT 'multiple_choice',
            section TEXT NOT NULL,
            question TEXT NOT NULL,
            options TEXT,  -- JSON array untuk pilihan
            correct_answer TEXT,  -- JSON (bisa string, array, boolean, object)
            points INTEGER DEFAULT 10,
            audio_url TEXT,
            image_url TEXT,
            explanation TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (paket_id) REFERENCES paket_quiz (id) ON DELETE CASCADE,
            UNIQUE(paket_id, number)
        )
    ''')
    
    # Tabel Quiz Attempts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            student_name TEXT NOT NULL,
            class TEXT NOT NULL,
            paket_id INTEGER NOT NULL,
            start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            end_time TIMESTAMP,
            total_score INTEGER DEFAULT 0,
            max_score INTEGER DEFAULT 0,
            percentage REAL DEFAULT 0,
            violations INTEGER DEFAULT 0,
            status TEXT DEFAULT 'in-progress',
            FOREIGN KEY (student_id) REFERENCES students (student_id),
            FOREIGN KEY (paket_id) REFERENCES paket_quiz (id)
        )
    ''')
    
    # Tabel Answers
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            attempt_id INTEGER NOT NULL,
            question_id INTEGER NOT NULL,
            student_answer TEXT,
            is_correct BOOLEAN DEFAULT 0,
            points_earned INTEGER DEFAULT 0,
            FOREIGN KEY (attempt_id) REFERENCES attempts (id) ON DELETE CASCADE,
            FOREIGN KEY (question_id) REFERENCES questions (id)
        )
    ''')
    
    # Tabel Hasil Quiz (untuk laporan)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS hasil_quiz (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paket_id INTEGER NOT NULL,
            siswa_id TEXT NOT NULL,
            siswa_nama TEXT NOT NULL,
            siswa_kelas TEXT NOT NULL,
            skor INTEGER DEFAULT 0,
            max_skor INTEGER DEFAULT 0,
            persentase REAL DEFAULT 0,
            tanggal TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (paket_id) REFERENCES paket_quiz (id)
        )
    ''')
    
    # Insert default teacher
    cursor.execute('''
        INSERT OR IGNORE INTO teachers (username, password, name, email)
        VALUES (?, ?, ?, ?)
    ''', ('admin', 'admin123', 'Administrator', 'admin@quiz.com'))
    
    # Insert contoh paket dengan akses_kelas
    # NULL = belum di-assign, 'semua' = semua kelas, 'X-A,X-B' = kelas tertentu
    cursor.execute('''
        INSERT OR IGNORE INTO paket_quiz (id, nama_paket, deskripsi, waktu, akses_kelas)
        VALUES 
        (1, 'UTS Mandarin Kelas X', 'Ujian Tengah Semester - Untuk semua kelas', 90, 'semua'),
        (2, 'UAS Mandarin Kelas X', 'Ujian Akhir Semester - Khusus X-A dan X-B', 120, 'X-A,X-B'),
        (3, 'Quiz Harian 1', 'Vocabulary dasar - Khusus X-A', 30, 'X-A'),
        (4, 'Paket Baru', 'Paket contoh - Belum di-assign', 60, NULL)
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully with all features (akses kelas default NULL)!")

# ============= STUDENT FUNCTIONS =============

def add_student(name, class_name):
    """Tambah siswa baru dengan password random"""
    student_id = 'S' + ''.join(random.choices(string.digits, k=6))
    password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO students (student_id, name, class, password, is_active)
        VALUES (?, ?, ?, ?, 1)
    ''', (student_id, name, class_name, password))
    conn.commit()
    conn.close()
    
    return {
        'student_id': student_id,
        'name': name,
        'class': class_name,
        'password': password
    }

def get_student(student_id, password):
    """Cek login siswa"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM students 
        WHERE student_id = ? AND password = ? AND is_active = 1
    ''', (student_id, password))
    student = cursor.fetchone()
    conn.close()
    
    if student:
        return {
            'id': student[0],
            'student_id': student[1],
            'name': student[2],
            'class': student[3],
            'password': student[4],
            'created_at': student[5],
            'is_active': student[6]
        }
    return None

def get_all_students():
    """Ambil semua siswa"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM students ORDER BY class, name')
    students = cursor.fetchall()
    conn.close()
    
    result = []
    for s in students:
        result.append({
            'id': s[0],
            'student_id': s[1],
            'name': s[2],
            'class': s[3],
            'password': s[4],
            'created_at': s[5],
            'is_active': s[6]
        })
    return result

def update_student_class(student_id, new_class):
    """Update kelas siswa"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE students SET class = ? WHERE student_id = ?
    ''', (new_class, student_id))
    conn.commit()
    conn.close()
    return True

def delete_student(student_id):
    """Hapus siswa (permanen)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM students WHERE student_id = ?', (student_id,))
    conn.commit()
    conn.close()
    return True

def get_kelas_statistik():
    """Ambil statistik per kelas"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT class, COUNT(*) as jumlah, 
               SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) as aktif
        FROM students
        WHERE class IS NOT NULL AND class != ''
        GROUP BY class
        ORDER BY class
    ''')
    data = cursor.fetchall()
    conn.close()
    
    result = []
    for row in data:
        result.append({
            'kelas': row[0],
            'jumlah': row[1],
            'aktif': row[2]
        })
    return result

def update_all_students_class(kelas_lama, kelas_baru):
    """Update kelas untuk semua siswa dalam suatu kelas"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE students SET class = ? WHERE class = ?
    ''', (kelas_baru, kelas_lama))
    jumlah = cursor.rowcount
    conn.commit()
    conn.close()
    return jumlah

def delete_all_students_in_class(kelas):
    """Hapus semua siswa dalam suatu kelas"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM students WHERE class = ?', (kelas,))
    jumlah = cursor.rowcount
    conn.commit()
    conn.close()
    return jumlah

# ============= TEACHER FUNCTIONS =============

def check_teacher(username, password):
    """Cek login guru"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM teachers WHERE username = ? AND password = ?
    ''', (username, password))
    teacher = cursor.fetchone()
    conn.close()
    
    if teacher:
        return {
            'id': teacher[0],
            'username': teacher[1],
            'name': teacher[3],
            'email': teacher[4]
        }
    return None

def add_teacher(username, password, name, email=''):
    """Tambah guru baru"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO teachers (username, password, name, email)
        VALUES (?, ?, ?, ?)
    ''', (username, password, name, email))
    conn.commit()
    conn.close()
    return True

def reset_teacher_password(username, new_password):
    """Reset password guru"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE teachers SET password = ? WHERE username = ?
    ''', (new_password, username))
    conn.commit()
    conn.close()
    return True

def delete_teacher(username):
    """Hapus guru (kecuali admin)"""
    if username == 'admin':
        return False
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM teachers WHERE username = ?', (username,))
    conn.commit()
    conn.close()
    return True

# ============= PAKET QUIZ FUNCTIONS (UPDATE) =============

def add_paket(nama_paket, deskripsi, waktu=60, akses_kelas=None):
    """Tambah paket quiz baru (default akses_kelas = NULL = belum di-assign)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO paket_quiz (nama_paket, deskripsi, waktu, akses_kelas)
        VALUES (?, ?, ?, ?)
    ''', (nama_paket, deskripsi, waktu, akses_kelas))
    conn.commit()
    paket_id = cursor.lastrowid
    conn.close()
    return paket_id

def get_all_paket():
    """Ambil semua paket quiz"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.*, COUNT(q.id) as jumlah_soal 
        FROM paket_quiz p
        LEFT JOIN questions q ON p.id = q.paket_id
        GROUP BY p.id
        ORDER BY p.created_at DESC
    ''')
    pakets = cursor.fetchall()
    conn.close()
    
    result = []
    for p in pakets:
        result.append({
            'id': p[0],
            'nama_paket': p[1],
            'deskripsi': p[2],
            'waktu': p[3],
            'akses_kelas': p[4],  # Bisa None, 'semua', atau string kelas
            'created_at': p[5],
            'is_active': p[6],
            'jumlah_soal': p[7] if len(p) > 7 else 0
        })
    return result

def get_paket_by_id(paket_id):
    """Ambil paket berdasarkan ID"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM paket_quiz WHERE id = ?', (paket_id,))
    paket = cursor.fetchone()
    conn.close()
    
    if paket:
        return {
            'id': paket[0],
            'nama_paket': paket[1],
            'deskripsi': paket[2],
            'waktu': paket[3],
            'akses_kelas': paket[4],
            'created_at': paket[5],
            'is_active': paket[6]
        }
    return None

def update_paket(paket_id, nama_paket, deskripsi, waktu):
    """Update paket quiz (tanpa mengubah akses_kelas)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE paket_quiz 
        SET nama_paket = ?, deskripsi = ?, waktu = ?
        WHERE id = ?
    ''', (nama_paket, deskripsi, waktu, paket_id))
    conn.commit()
    conn.close()
    return True

def delete_paket(paket_id):
    """Hapus paket quiz (cascade ke questions)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM paket_quiz WHERE id = ?', (paket_id,))
    conn.commit()
    conn.close()
    return True

def update_paket_akses(paket_id, akses_kelas):
    """Update akses kelas untuk paket (NULL = belum di-assign, 'semua' = semua kelas)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE paket_quiz SET akses_kelas = ? WHERE id = ?
    ''', (akses_kelas, paket_id))
    conn.commit()
    conn.close()
    return True

# ============= PAKET KELAS FUNCTIONS =============

def add_paket_kelas(paket_id, kelas):
    """Tambah relasi paket dengan kelas"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR IGNORE INTO paket_kelas (paket_id, kelas)
        VALUES (?, ?)
    ''', (paket_id, kelas))
    conn.commit()
    conn.close()
    return True

def get_paket_kelas(paket_id):
    """Ambil semua kelas yang terhubung dengan paket"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT kelas FROM paket_kelas WHERE paket_id = ?
        ORDER BY kelas
    ''', (paket_id,))
    kelas = cursor.fetchall()
    conn.close()
    return [k[0] for k in kelas]

def delete_all_paket_kelas(paket_id):
    """Hapus semua relasi kelas untuk paket"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM paket_kelas WHERE paket_id = ?', (paket_id,))
    conn.commit()
    conn.close()
    return True

def get_paket_untuk_kelas(kelas_siswa):
    """Ambil semua paket yang bisa diakses oleh kelas tertentu
       - akses_kelas = 'semua' (untuk semua kelas)
       - akses_kelas mengandung kelas siswa
       - akses_kelas TIDAK NULL (NULL berarti belum di-assign)
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.id, p.nama_paket, p.deskripsi, p.waktu, COUNT(q.id) as jumlah_soal
        FROM paket_quiz p
        LEFT JOIN questions q ON p.id = q.paket_id
        WHERE p.is_active = 1 
        AND p.akses_kelas IS NOT NULL
        AND (p.akses_kelas = 'semua' OR p.akses_kelas LIKE ?)
        GROUP BY p.id
        ORDER BY p.created_at DESC
    ''', (f'%{kelas_siswa}%',))
    pakets = cursor.fetchall()
    conn.close()
    
    result = []
    for p in pakets:
        result.append({
            'id': p[0],
            'nama_paket': p[1],
            'deskripsi': p[2],
            'waktu': p[3],
            'jumlah_soal': p[4]
        })
    return result

# ============= QUESTION FUNCTIONS =============

def add_question(paket_id, number, tipe_soal, section, question, options, correct_answer, points=10, audio_url=None, image_url=None, explanation=None):
    """Tambah soal baru dengan tipe yang berbeda"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    options_json = json.dumps(options) if options else None
    correct_json = json.dumps(correct_answer) if correct_answer is not None else None
    
    cursor.execute('''
        INSERT OR REPLACE INTO questions 
        (paket_id, number, tipe_soal, section, question, options, correct_answer, points, audio_url, image_url, explanation)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (paket_id, number, tipe_soal, section, question, options_json, correct_json, points, audio_url, image_url, explanation))
    
    question_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return question_id

def get_questions_by_paket(paket_id):
    """Ambil semua soal dalam satu paket"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, number, tipe_soal, section, question, options, correct_answer, points, audio_url, image_url, explanation
        FROM questions 
        WHERE paket_id = ?
        ORDER BY number
    ''', (paket_id,))
    questions = cursor.fetchall()
    conn.close()
    
    result = []
    for q in questions:
        result.append({
            'id': q[0],
            'number': q[1],
            'tipe_soal': q[2],
            'section': q[3],
            'question': q[4],
            'options': json.loads(q[5]) if q[5] else [],
            'correct_answer': json.loads(q[6]) if q[6] else None,
            'points': q[7],
            'audio_url': q[8],
            'image_url': q[9],
            'explanation': q[10]
        })
    return result

def get_all_questions():
    """Ambil semua soal (tanpa filter paket)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM questions ORDER BY paket_id, number')
    questions = cursor.fetchall()
    conn.close()
    
    result = []
    for q in questions:
        result.append({
            'id': q[0],
            'paket_id': q[1],
            'number': q[2],
            'tipe_soal': q[3],
            'section': q[4],
            'question': q[5],
            'options': json.loads(q[6]) if q[6] else [],
            'correct_answer': json.loads(q[7]) if q[7] else None,
            'points': q[8],
            'audio_url': q[9],
            'image_url': q[10],
            'explanation': q[11],
            'created_at': q[12]
        })
    return result

def get_question(question_id):
    """Ambil satu soal berdasarkan ID"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM questions WHERE id = ?', (question_id,))
    q = cursor.fetchone()
    conn.close()
    
    if q:
        return {
            'id': q[0],
            'paket_id': q[1],
            'number': q[2],
            'tipe_soal': q[3],
            'section': q[4],
            'question': q[5],
            'options': json.loads(q[6]) if q[6] else [],
            'correct_answer': json.loads(q[7]) if q[7] else None,
            'points': q[8],
            'audio_url': q[9],
            'image_url': q[10],
            'explanation': q[11],
            'created_at': q[12]
        }
    return None

def delete_question(question_id):
    """Hapus soal"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM questions WHERE id = ?', (question_id,))
    conn.commit()
    conn.close()
    return True

def delete_all_questions():
    """Hapus semua soal (untuk testing)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM questions')
    conn.commit()
    conn.close()
    return True

# ============= ATTEMPT FUNCTIONS =============

def start_attempt(student_id, student_name, student_class, paket_id):
    """Memulai attempt baru"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO attempts (student_id, student_name, class, paket_id, status)
        VALUES (?, ?, ?, ?, 'in-progress')
    ''', (student_id, student_name, student_class, paket_id))
    conn.commit()
    attempt_id = cursor.lastrowid
    conn.close()
    return attempt_id

def save_answer(attempt_id, question_id, student_answer, is_correct, points_earned):
    """Menyimpan jawaban"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    answer_json = json.dumps(student_answer) if student_answer is not None else None
    
    cursor.execute('''
        INSERT INTO answers (attempt_id, question_id, student_answer, is_correct, points_earned)
        VALUES (?, ?, ?, ?, ?)
    ''', (attempt_id, question_id, answer_json, is_correct, points_earned))
    
    conn.commit()
    conn.close()

def finish_attempt(attempt_id, total_score, max_score, percentage, violations):
    """Menyelesaikan attempt"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE attempts 
        SET total_score = ?, max_score = ?, percentage = ?, 
            violations = ?, status = 'completed', end_time = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (total_score, max_score, percentage, violations, attempt_id))
    conn.commit()
    conn.close()

def get_attempt(attempt_id):
    """Ambil detail attempt"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM attempts WHERE id = ?', (attempt_id,))
    a = cursor.fetchone()
    conn.close()
    
    if a:
        return {
            'id': a[0],
            'student_id': a[1],
            'student_name': a[2],
            'class': a[3],
            'paket_id': a[4],
            'start_time': a[5],
            'end_time': a[6],
            'total_score': a[7],
            'max_score': a[8],
            'percentage': a[9],
            'violations': a[10],
            'status': a[11]
        }
    return None

def get_answers_by_attempt(attempt_id):
    """Ambil semua jawaban dalam satu attempt"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT a.*, q.question, q.correct_answer, q.points
        FROM answers a
        JOIN questions q ON a.question_id = q.id
        WHERE a.attempt_id = ?
    ''', (attempt_id,))
    answers = cursor.fetchall()
    conn.close()
    
    result = []
    for a in answers:
        result.append({
            'id': a[0],
            'attempt_id': a[1],
            'question_id': a[2],
            'student_answer': json.loads(a[3]) if a[3] else None,
            'is_correct': a[4],
            'points_earned': a[5],
            'question': a[6],
            'correct_answer': json.loads(a[7]) if a[7] else None,
            'max_points': a[8]
        })
    return result

# Initialize database
if __name__ == '__main__':
    init_database()
    print("✅ Database siap digunakan dengan semua fitur (akses kelas default NULL)!")