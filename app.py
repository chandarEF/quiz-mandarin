from flask import Flask, render_template, request, jsonify, redirect, url_for, session, send_file
import os
import json
import sqlite3
from datetime import timedelta
import random
import string
import pandas as pd
from io import BytesIO
from werkzeug.utils import secure_filename
import time
from functools import wraps

# ============= 1. INISIALISASI APP =============
app = Flask(__name__)
app.secret_key = 'rahasia123456789'
app.permanent_session_lifetime = timedelta(hours=2)

# ============= 2. ROUTES HALAMAN (PUBLIC) =============

@app.route('/')
def index():
    """Halaman login siswa"""
    # Hapus session jika ada
    session.clear()
    return render_template('index.html')

@app.route('/quiz')
def quiz():
    """Halaman quiz"""
    return render_template('quiz.html')

@app.route('/login-guru')
def login_guru():
    """Halaman login guru"""
    # Hapus session jika ada
    session.clear()
    return render_template('login_guru.html')

# ============= 3. MIDDLEWARE UNTUK PROTEKSI HALAMAN GURU =============

def teacher_required(f):
    """Decorator untuk memastikan guru sudah login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'teacher_id' not in session:
            return redirect(url_for('login_guru'))
        return f(*args, **kwargs)
    return decorated_function

# ============= 4. ROUTES HALAMAN GURU (DENGAN PROTEKSI) =============

@app.route('/teacher/dashboard')
@teacher_required
def teacher_dashboard():
    """Halaman dashboard guru"""
    return render_template('teacher/dashboard.html')

@app.route('/teacher/paket-quiz')
@teacher_required
def teacher_paket():
    """Halaman kelola paket quiz"""
    return render_template('teacher/paket_quiz.html')

@app.route('/teacher/siswa')
@teacher_required
def teacher_siswa():
    """Halaman kelola siswa"""
    return render_template('teacher/siswa.html')

@app.route('/teacher/laporan')
@teacher_required
def teacher_laporan():
    """Halaman laporan nilai"""
    return render_template('teacher/laporan.html')

@app.route('/teacher/soal/<int:paket_id>')
@teacher_required
def teacher_soal(paket_id):
    """Halaman kelola soal per paket"""
    return render_template('teacher/soal.html', paket_id=paket_id)

@app.route('/teacher/kelola-guru')
@teacher_required
def teacher_kelola_guru():
    """Halaman kelola akun guru"""
    return render_template('teacher/kelola_guru.html')

# ============= 5. API ENDPOINTS =============

# ============= API QUESTIONS =============
@app.route('/api/questions', methods=['GET'])
def get_questions():
    """API untuk mengambil soal"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, number, tipe_soal, section, question, options, correct_answer, points, audio_url, image_url 
            FROM questions 
            ORDER BY number
        ''')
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
                'image_url': q[9]
            })
        return jsonify(result)
    except Exception as e:
        print("Error:", e)
        return jsonify([])

@app.route('/api/questions/<int:soal_id>', methods=['DELETE'])
def hapus_soal(soal_id):
    """Hapus soal berdasarkan ID"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM questions WHERE id = ?', (soal_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API LOGIN SISWA =============
@app.route('/api/student/login', methods=['POST'])
def student_login():
    """API untuk login siswa"""
    try:
        data = request.json
        nis = data.get('nis')
        password = data.get('password')
        
        if not nis or not password:
            return jsonify({'success': False, 'message': 'NIS dan Password harus diisi'}), 400
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Cek login siswa
        cursor.execute('''
            SELECT id, student_id, name, class, password, created_at, is_active
            FROM students 
            WHERE student_id = ? AND password = ? AND is_active = 1
        ''', (nis, password))
        
        student = cursor.fetchone()
        conn.close()
        
        if student:
            # Simpan session siswa
            session['student_id'] = student[1]
            session['student_name'] = student[2]
            session['student_class'] = student[3]
            
            return jsonify({
                'success': True,
                'student': {
                    'id': student[0],
                    'student_id': student[1],
                    'name': student[2],
                    'class': student[3],
                    'created_at': student[5]
                }
            })
        else:
            return jsonify({'success': False, 'message': 'NIS atau Password salah'}), 401
            
    except Exception as e:
        print("Error in student_login:", str(e))
        return jsonify({'success': False, 'message': 'Terjadi kesalahan server'}), 500

# ============= API LOGIN GURU =============
@app.route('/api/teacher/login', methods=['POST'])
def teacher_login():
    """API untuk login guru"""
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username dan password harus diisi'}), 400
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Cek login guru
        cursor.execute('''
            SELECT id, username, name, email, created_at
            FROM teachers 
            WHERE username = ? AND password = ?
        ''', (username, password))
        
        teacher = cursor.fetchone()
        conn.close()
        
        if teacher:
            # Simpan session
            session.permanent = True
            session['teacher_id'] = teacher[0]
            session['teacher_username'] = teacher[1]
            session['teacher_name'] = teacher[2]
            
            return jsonify({
                'success': True,
                'message': 'Login berhasil',
                'redirect': '/teacher/dashboard',
                'teacher': {
                    'id': teacher[0],
                    'username': teacher[1],
                    'name': teacher[2],
                    'email': teacher[3]
                }
            })
        else:
            return jsonify({'success': False, 'message': 'Username atau password salah'}), 401
            
    except Exception as e:
        print("Error in teacher_login:", str(e))
        return jsonify({'success': False, 'message': 'Terjadi kesalahan server'}), 500

# ============= API LOGOUT GURU =============
@app.route('/api/teacher/logout', methods=['POST'])
def teacher_logout():
    """API untuk logout guru"""
    try:
        # Hapus session guru
        session.pop('teacher_id', None)
        session.pop('teacher_username', None)
        session.pop('teacher_name', None)
        
        return jsonify({
            'success': True,
            'message': 'Logout berhasil',
            'redirect': '/login-guru'
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

# ============= API CEK SESSION GURU =============
@app.route('/api/teacher/check-session', methods=['GET'])
def check_teacher_session():
    """Cek apakah guru sudah login"""
    try:
        if 'teacher_id' in session:
            return jsonify({
                'logged_in': True,
                'teacher': {
                    'id': session.get('teacher_id'),
                    'username': session.get('teacher_username'),
                    'name': session.get('teacher_name')
                }
            })
        else:
            return jsonify({'logged_in': False})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API UPLOAD AUDIO =============
@app.route('/api/upload-audio', methods=['POST'])
def upload_audio():
    """Upload file audio untuk soal listening"""
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'Tidak ada file'}), 400
        
        file = request.files['audio']
        
        if file.filename == '':
            return jsonify({'error': 'Tidak ada file dipilih'}), 400
        
        # Cek ekstensi file
        allowed_extensions = {'mp3', 'wav', 'ogg', 'm4a'}
        if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
            # Buat nama file unik
            filename = secure_filename(file.filename)
            unique_filename = f"{int(time.time())}_{filename}"
            
            # Simpan file
            upload_folder = 'static/audio'
            os.makedirs(upload_folder, exist_ok=True)
            file.save(os.path.join(upload_folder, unique_filename))
            
            # Kembalikan URL
            audio_url = f"/static/audio/{unique_filename}"
            return jsonify({'success': True, 'url': audio_url})
        else:
            return jsonify({'error': 'Format file tidak didukung. Gunakan MP3, WAV, OGG'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API UPLOAD GAMBAR =============
@app.route('/api/upload-image', methods=['POST'])
def upload_image():
    """Upload file gambar untuk soal"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'Tidak ada file'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'error': 'Tidak ada file dipilih'}), 400
        
        # Cek ekstensi file
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
            # Buat nama file unik
            filename = secure_filename(file.filename)
            unique_filename = f"{int(time.time())}_{filename}"
            
            # Simpan file
            upload_folder = 'static/images'
            os.makedirs(upload_folder, exist_ok=True)
            file.save(os.path.join(upload_folder, unique_filename))
            
            # Kembalikan URL
            image_url = f"/static/images/{unique_filename}"
            return jsonify({'success': True, 'url': image_url})
        else:
            return jsonify({'error': 'Format file tidak didukung. Gunakan PNG, JPG, GIF'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API LAPORAN =============
@app.route('/api/laporan', methods=['GET'])
def get_laporan():
    """API untuk mengambil data laporan nilai"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Ambil semua hasil quiz dengan detail
        cursor.execute('''
            SELECT 
                h.id,
                h.paket_id,
                p.nama_paket,
                h.siswa_id,
                h.siswa_nama,
                h.siswa_kelas,
                h.skor,
                h.max_skor,
                h.persentase,
                h.tanggal
            FROM hasil_quiz h
            JOIN paket_quiz p ON h.paket_id = p.id
            ORDER BY h.tanggal DESC
        ''')
        
        laporan = cursor.fetchall()
        conn.close()
        
        result = []
        for l in laporan:
            result.append({
                'id': l[0],
                'paket_id': l[1],
                'paket_nama': l[2],
                'siswa_id': l[3],
                'siswa_nama': l[4],
                'siswa_kelas': l[5],
                'skor': l[6],
                'max_skor': l[7],
                'persentase': l[8],
                'tanggal': l[9]
            })
        
        return jsonify(result)
    except Exception as e:
        print("Error:", e)
        return jsonify([])

@app.route('/api/laporan/statistik', methods=['GET'])
def get_laporan_statistik():
    """API untuk statistik laporan"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Statistik umum
        cursor.execute('''
            SELECT 
                COUNT(*) as total_ujian,
                AVG(persentase) as rata_rata,
                MAX(persentase) as tertinggi,
                MIN(persentase) as terendah
            FROM hasil_quiz
        ''')
        
        stats = cursor.fetchone()
        
        # Statistik per paket
        cursor.execute('''
            SELECT 
                p.nama_paket,
                COUNT(h.id) as jumlah_ujian,
                AVG(h.persentase) as rata_rata
            FROM paket_quiz p
            LEFT JOIN hasil_quiz h ON p.id = h.paket_id
            GROUP BY p.id
        ''')
        
        per_paket = cursor.fetchall()
        conn.close()
        
        return jsonify({
            'total_ujian': stats[0] or 0,
            'rata_rata': round(stats[1] or 0, 1),
            'tertinggi': stats[2] or 0,
            'terendah': stats[3] or 0,
            'per_paket': [
                {'nama': p[0], 'jumlah': p[1], 'rata': round(p[2] or 0, 1)} 
                for p in per_paket
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API PAKET QUIZ =============
@app.route('/api/paket-quiz', methods=['GET'])
def get_paket_quiz():
    """Ambil semua paket quiz (dengan informasi akses kelas)"""
    try:
        conn = sqlite3.connect('quiz.db')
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
            # Handle akses_kelas (bisa None, 'semua', atau string kelas)
            akses_kelas = p[4] if len(p) > 4 else None
            jumlah_soal = p[7] if len(p) > 7 else 0
            
            result.append({
                'id': p[0],
                'nama_paket': p[1],
                'deskripsi': p[2],
                'waktu': p[3],
                'akses_kelas': akses_kelas,  # None = belum di-assign
                'created_at': p[5],
                'is_active': p[6],
                'jumlah_soal': jumlah_soal
            })
        return jsonify(result)
    except Exception as e:
        print("Error:", e)
        return jsonify([])

@app.route('/api/paket-quiz', methods=['POST'])
def tambah_paket():
    """Tambah paket quiz baru (default akses_kelas = NULL)"""
    data = request.json
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Paket baru default akses_kelas = NULL (belum di-assign)
        cursor.execute('''
            INSERT INTO paket_quiz (nama_paket, deskripsi, waktu, akses_kelas)
            VALUES (?, ?, ?, ?)
        ''', (data['nama_paket'], data.get('deskripsi', ''), data.get('waktu', 60), None))
        
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/paket-quiz/<int:paket_id>', methods=['DELETE'])
def hapus_paket(paket_id):
    """Hapus paket quiz dan semua soalnya"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        # Hapus soal dalam paket
        cursor.execute('DELETE FROM questions WHERE paket_id = ?', (paket_id,))
        # Hapus hasil quiz
        cursor.execute('DELETE FROM hasil_quiz WHERE paket_id = ?', (paket_id,))
        # Hapus relasi paket_kelas
        cursor.execute('DELETE FROM paket_kelas WHERE paket_id = ?', (paket_id,))
        # Hapus paket
        cursor.execute('DELETE FROM paket_quiz WHERE id = ?', (paket_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/paket-quiz/<int:paket_id>', methods=['PUT'])
def edit_paket(paket_id):
    """Edit paket quiz (tanpa mengubah akses_kelas)"""
    data = request.json
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE paket_quiz 
            SET nama_paket = ?, deskripsi = ?, waktu = ?
            WHERE id = ?
        ''', (data['nama_paket'], data.get('deskripsi', ''), data.get('waktu', 60), paket_id))
        
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/paket-quiz/<int:paket_id>/duplicate', methods=['POST'])
def duplicate_paket(paket_id):
    """Duplikasi paket beserta soalnya"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Ambil data paket asli (termasuk akses_kelas)
        cursor.execute('SELECT nama_paket, deskripsi, waktu, akses_kelas FROM paket_quiz WHERE id = ?', (paket_id,))
        paket_asli = cursor.fetchone()
        
        if not paket_asli:
            return jsonify({'error': 'Paket tidak ditemukan'}), 404
        
        # Buat paket baru dengan akses_kelas yang sama
        cursor.execute('''
            INSERT INTO paket_quiz (nama_paket, deskripsi, waktu, akses_kelas)
            VALUES (?, ?, ?, ?)
        ''', (f"Copy of {paket_asli[0]}", paket_asli[1], paket_asli[2], paket_asli[3]))
        
        paket_baru_id = cursor.lastrowid
        
        # Duplikasi semua soal
        cursor.execute('''
            SELECT number, tipe_soal, section, question, options, correct_answer, points, audio_url, image_url
            FROM questions 
            WHERE paket_id = ?
        ''', (paket_id,))
        
        soal_asli = cursor.fetchall()
        
        for soal in soal_asli:
            cursor.execute('''
                INSERT INTO questions (paket_id, number, tipe_soal, section, question, options, correct_answer, points, audio_url, image_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (paket_baru_id, soal[0], soal[1], soal[2], soal[3], soal[4], soal[5], soal[6], soal[7], soal[8]))
        
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'new_id': paket_baru_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API SOAL PER PAKET =============
@app.route('/api/paket-quiz/<int:paket_id>/soal', methods=['GET'])
def get_soal_per_paket(paket_id):
    """Ambil soal berdasarkan paket"""
    try:
        conn = sqlite3.connect('quiz.db')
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
        return jsonify(result)
    except Exception as e:
        print("Error:", e)
        return jsonify([])

@app.route('/api/paket-quiz/<int:paket_id>/soal', methods=['POST'])
def tambah_soal(paket_id):
    """Tambah soal baru ke paket (dengan tipe soal)"""
    data = request.json
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Validasi tipe_soal
        tipe_soal = data.get('tipe_soal', 'multiple_choice')
        valid_tipes = ['multiple_choice', 'true_false', 'multi_select', 'drag_drop', 'dropdown', 'reorder']
        if tipe_soal not in valid_tipes:
            return jsonify({'error': 'Tipe soal tidak valid'}), 400
        
        # Cek apakah nomor sudah ada
        cursor.execute('SELECT id FROM questions WHERE paket_id = ? AND number = ?', 
                      (paket_id, data['number']))
        existing = cursor.fetchone()
        
        if existing:
            # Update jika sudah ada
            cursor.execute('''
                UPDATE questions 
                SET tipe_soal = ?, section = ?, question = ?, options = ?, correct_answer = ?, 
                    points = ?, audio_url = ?, image_url = ?, explanation = ?
                WHERE paket_id = ? AND number = ?
            ''', (tipe_soal, data['section'], data['question'], 
                  json.dumps(data.get('options', [])),
                  json.dumps(data['correct_answer']), data['points'], 
                  data.get('audio_url'), data.get('image_url'), data.get('explanation'),
                  paket_id, data['number']))
        else:
            # Insert baru
            cursor.execute('''
                INSERT INTO questions 
                (paket_id, number, tipe_soal, section, question, options, correct_answer, points, audio_url, image_url, explanation)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (paket_id, data['number'], tipe_soal, data['section'], data['question'],
                  json.dumps(data.get('options', [])),
                  json.dumps(data['correct_answer']), data['points'],
                  data.get('audio_url'), data.get('image_url'), data.get('explanation')))
        
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        print("Error in tambah_soal:", str(e))
        return jsonify({'error': str(e)}), 400

# ============= API KOREKSI JAWABAN =============
@app.route('/api/koreksi-jawaban', methods=['POST'])
def koreksi_jawaban():
    """Koreksi jawaban siswa berdasarkan tipe soal"""
    data = request.json
    soal_id = data.get('soal_id')
    jawaban_siswa = data.get('jawaban')
    
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        cursor.execute('SELECT tipe_soal, correct_answer, points FROM questions WHERE id = ?', (soal_id,))
        soal = cursor.fetchone()
        conn.close()
        
        if not soal:
            return jsonify({'error': 'Soal tidak ditemukan'}), 404
        
        tipe_soal, correct_answer_json, points = soal
        correct_answer = json.loads(correct_answer_json)
        
        is_correct = False
        points_earned = 0
        
        # Koreksi berdasarkan tipe soal
        if tipe_soal == 'multiple_choice':
            is_correct = (jawaban_siswa == correct_answer)
        elif tipe_soal == 'true_false':
            is_correct = (jawaban_siswa == correct_answer)
        elif tipe_soal == 'multi_select':
            if isinstance(jawaban_siswa, list) and isinstance(correct_answer, list):
                is_correct = set(jawaban_siswa) == set(correct_answer)
        elif tipe_soal == 'drag_drop':
            if isinstance(jawaban_siswa, dict) and isinstance(correct_answer, dict):
                is_correct = (jawaban_siswa == correct_answer)
        elif tipe_soal == 'dropdown':
            is_correct = (jawaban_siswa == correct_answer)
        elif tipe_soal == 'reorder':
            if isinstance(jawaban_siswa, list) and isinstance(correct_answer, list):
                is_correct = (jawaban_siswa == correct_answer)
        
        if is_correct:
            points_earned = points
        
        return jsonify({
            'is_correct': is_correct,
            'points_earned': points_earned,
            'correct_answer': correct_answer
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API EXPORT NILAI =============
@app.route('/api/export-nilai/<int:paket_id>')
def export_nilai(paket_id):
    """Export nilai siswa ke Excel"""
    try:
        conn = sqlite3.connect('quiz.db')
        
        # Query hasil quiz
        query = '''
            SELECT 
                h.siswa_nama as Nama,
                h.siswa_kelas as Kelas,
                h.skor as Skor,
                h.max_skor as "Skor Maksimal",
                h.persentase as Persentase,
                h.tanggal as Tanggal
            FROM hasil_quiz h
            JOIN paket_quiz p ON h.paket_id = p.id
            WHERE h.paket_id = ?
            ORDER BY h.persentase DESC
        '''
        
        df = pd.read_sql_query(query, conn, params=(paket_id,))
        conn.close()
        
        # Buat file Excel di memory
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Nilai Quiz', index=False)
        
        output.seek(0)
        
        # Ambil nama paket untuk nama file
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        cursor.execute('SELECT nama_paket FROM paket_quiz WHERE id = ?', (paket_id,))
        result = cursor.fetchone()
        nama_paket = result[0] if result else 'Quiz'
        conn.close()
        
        filename = f"Nilai_{nama_paket}.xlsx".replace(' ', '_')
        
        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    except Exception as e:
        return str(e), 400

# ============= API STATISTIK PER PAKET =============
@app.route('/api/statistik/<int:paket_id>')
def statistik_paket(paket_id):
    """Statistik per paket"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total_siswa,
                AVG(persentase) as rata_rata,
                MAX(persentase) as tertinggi,
                MIN(persentase) as terendah
            FROM hasil_quiz
            WHERE paket_id = ?
        ''', (paket_id,))
        
        stats = cursor.fetchone()
        conn.close()
        
        return jsonify({
            'total_siswa': stats[0] or 0,
            'rata_rata': round(stats[1] or 0, 1),
            'tertinggi': stats[2] or 0,
            'terendah': stats[3] or 0
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API SISWA =============
@app.route('/api/siswa', methods=['GET'])
def get_siswa():
    """Ambil semua data siswa"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, student_id, name, class, password, created_at, is_active
            FROM students
            ORDER BY class, name
        ''')
        siswa = cursor.fetchall()
        conn.close()
        
        result = []
        for s in siswa:
            result.append({
                'id': s[0],
                'student_id': s[1],
                'name': s[2],
                'class': s[3],
                'password': s[4],
                'created_at': s[5],
                'is_active': s[6] if len(s) > 6 else 1
            })
        return jsonify(result)
    except Exception as e:
        print("Error in /api/siswa:", str(e))
        return jsonify({'error': str(e)}), 500

@app.route('/api/reset-password/<siswa_id>', methods=['POST'])
def reset_password(siswa_id):
    """Reset password siswa"""
    try:
        # Generate password random 8 karakter
        new_password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE students SET password = ? WHERE student_id = ?
        ''', (new_password, siswa_id))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True, 
            'new_password': new_password,
            'message': f'Password baru: {new_password}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/siswa', methods=['POST'])
def tambah_siswa():
    """Tambah siswa baru"""
    data = request.json
    try:
        # Generate student_id dan password
        student_id = 'S' + ''.join(random.choices(string.digits, k=6))
        password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO students (student_id, name, class, password, is_active)
            VALUES (?, ?, ?, ?, 1)
        ''', (student_id, data['name'], data['class'], password))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'student_id': student_id,
            'password': password
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/siswa/<siswa_id>/toggle', methods=['POST'])
def toggle_siswa(siswa_id):
    """Aktif/nonaktifkan siswa"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Ambil status saat ini
        cursor.execute('SELECT is_active FROM students WHERE student_id = ?', (siswa_id,))
        current = cursor.fetchone()
        
        if not current:
            return jsonify({'error': 'Siswa tidak ditemukan'}), 404
        
        # Balik status
        new_status = 0 if current[0] == 1 else 1
        
        cursor.execute('UPDATE students SET is_active = ? WHERE student_id = ?', (new_status, siswa_id))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'is_active': new_status})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API IMPORT SISWA =============
@app.route('/api/import-siswa', methods=['POST'])
def import_siswa():
    """Import data siswa dari file Excel/CSV"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Tidak ada file'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'Tidak ada file dipilih'}), 400
        
        # Baca file berdasarkan ekstensi
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            # Excel file
            df = pd.read_excel(file)
        
        # Validasi kolom yang diperlukan
        required_columns = ['nama', 'kelas']
        df.columns = df.columns.str.lower()
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            return jsonify({
                'error': f'Kolom wajib tidak ditemukan: {", ".join(missing_columns)}. Kolom yang diperlukan: Nama, Kelas'
            }), 400
        
        # Proses import
        results = []
        errors = []
        success_count = 0
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        for index, row in df.iterrows():
            try:
                nama = row['nama']
                kelas = row['kelas']
                
                # Validasi data tidak kosong
                if pd.isna(nama) or not str(nama).strip():
                    errors.append(f"Baris {index+2}: Nama tidak boleh kosong")
                    continue
                    
                if pd.isna(kelas) or not str(kelas).strip():
                    errors.append(f"Baris {index+2}: Kelas tidak boleh kosong")
                    continue
                
                # Gunakan NIS dari file jika ada, atau generate baru
                if 'nis' in df.columns and pd.notna(row['nis']):
                    student_id = str(row['nis']).strip()
                    # Cek apakah NIS sudah ada
                    cursor.execute('SELECT id FROM students WHERE student_id = ?', (student_id,))
                    if cursor.fetchone():
                        errors.append(f"Baris {index+2}: NIS {student_id} sudah ada")
                        continue
                else:
                    # Generate NIS unik
                    while True:
                        student_id = 'S' + ''.join(random.choices(string.digits, k=6))
                        cursor.execute('SELECT id FROM students WHERE student_id = ?', (student_id,))
                        if not cursor.fetchone():
                            break
                
                # Gunakan password dari file jika ada, atau generate baru
                if 'password' in df.columns and pd.notna(row['password']):
                    password = str(row['password']).strip()
                else:
                    password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
                
                # Insert ke database
                cursor.execute('''
                    INSERT INTO students (student_id, name, class, password, is_active)
                    VALUES (?, ?, ?, ?, 1)
                ''', (student_id, nama.strip(), kelas.strip(), password))
                
                results.append({
                    'row': index + 2,
                    'nis': student_id,
                    'nama': nama,
                    'kelas': kelas,
                    'password': password,
                    'status': 'sukses'
                })
                success_count += 1
                
            except Exception as e:
                errors.append(f"Baris {index+2}: {str(e)}")
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'total': len(df),
            'sukses': success_count,
            'gagal': len(errors),
            'results': results,
            'errors': errors
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API DOWNLOAD TEMPLATE SISWA =============
@app.route('/api/download-template-siswa')
def download_template_siswa():
    """Download template Excel untuk import siswa"""
    try:
        # Buat data template
        data = {
            'NIS': ['S123456', 'S123457', ''],
            'Nama': ['Budi Santoso', 'Siti Aminah', 'Contoh Siswa'],
            'Kelas': ['X-A', 'X-A', 'X-B'],
            'Password': ['', '', '']
        }
        
        df = pd.DataFrame(data)
        
        # Buat file Excel di memory
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Template Siswa', index=False)
            
            # Tambahkan sheet petunjuk
            petunjuk = pd.DataFrame({
                'Petunjuk': [
                    '1. Isi NIS (kosongkan untuk generate otomatis)',
                    '2. Isi Nama (wajib)',
                    '3. Isi Kelas (wajib)',
                    '4. Password (kosongkan untuk generate otomatis)',
                    '5. Simpan file sebagai .xlsx',
                    '6. Upload melalui menu Import Siswa'
                ]
            })
            petunjuk.to_excel(writer, sheet_name='Petunjuk', index=False)
        
        output.seek(0)
        
        return send_file(
            output,
            as_attachment=True,
            download_name='template_import_siswa.xlsx',
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    except Exception as e:
        return str(e), 400

# ============= API EXPORT SISWA =============
@app.route('/api/export-siswa')
def export_siswa():
    """Export semua data siswa ke Excel"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Ambil semua data siswa
        cursor.execute('''
            SELECT student_id, name, class, password, 
                   CASE WHEN is_active = 1 THEN 'Aktif' ELSE 'Nonaktif' END as status
            FROM students
            ORDER BY class, name
        ''')
        
        siswa = cursor.fetchall()
        conn.close()
        
        if not siswa:
            return jsonify({'error': 'Tidak ada data siswa'}), 404
        
        # Buat DataFrame
        data = []
        for s in siswa:
            data.append({
                'NIS': s[0],
                'Nama': s[1],
                'Kelas': s[2],
                'Password': s[3],
                'Status': s[4]
            })
        
        df = pd.DataFrame(data)
        
        # Buat file Excel di memory
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Data Siswa', index=False)
            
            # Atur lebar kolom
            worksheet = writer.sheets['Data Siswa']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 30)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        output.seek(0)
        
        # Buat nama file dengan timestamp
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"data_siswa_{timestamp}.xlsx"
        
        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        return str(e), 400

# ============= API EXPORT SISWA FILTERED =============
@app.route('/api/export-siswa-filtered', methods=['POST'])
def export_siswa_filtered():
    """Export data siswa berdasarkan filter (dari frontend)"""
    try:
        data = request.json
        filtered_data = data.get('data', [])
        
        if not filtered_data:
            return jsonify({'error': 'Tidak ada data untuk diexport'}), 400
        
        # Buat DataFrame dari data yang difilter
        df = pd.DataFrame(filtered_data)
        
        # Buat file Excel di memory
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Data Siswa', index=False)
        
        output.seek(0)
        
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"data_siswa_filtered_{timestamp}.xlsx"
        
        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        return str(e), 400

# ============= API EXPORT SISWA CSV =============
@app.route('/api/export-siswa-csv')
def export_siswa_csv():
    """Export semua data siswa ke CSV"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Ambil semua data siswa
        cursor.execute('''
            SELECT student_id, name, class, password, 
                   CASE WHEN is_active = 1 THEN 'Aktif' ELSE 'Nonaktif' END as status
            FROM students
            ORDER BY class, name
        ''')
        
        siswa = cursor.fetchall()
        conn.close()
        
        if not siswa:
            return jsonify({'error': 'Tidak ada data siswa'}), 404
        
        # Buat CSV string
        csv_content = "NIS,Nama,Kelas,Password,Status\n"
        for s in siswa:
            csv_content += f'"{s[0]}","{s[1]}","{s[2]}","{s[3]}","{s[4]}"\n'
        
        # Buat file CSV di memory
        output = BytesIO()
        output.write(csv_content.encode('utf-8'))
        output.seek(0)
        
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"data_siswa_{timestamp}.csv"
        
        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='text/csv'
        )
        
    except Exception as e:
        return str(e), 400

# ============= API GURU =============
@app.route('/api/guru', methods=['GET'])
def get_guru():
    """Ambil semua data guru"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, username, name, email, created_at
            FROM teachers
            ORDER BY username
        ''')
        guru = cursor.fetchall()
        conn.close()
        
        result = []
        for g in guru:
            result.append({
                'id': g[0],
                'username': g[1],
                'name': g[2],
                'email': g[3] or '',
                'created_at': g[4]
            })
        return jsonify(result)
    except Exception as e:
        print("Error in /api/guru:", str(e))
        return jsonify({'error': str(e)}), 500

@app.route('/api/guru', methods=['POST'])
def tambah_guru():
    """Tambah guru baru"""
    data = request.json
    try:
        # Validasi input
        if not data or not data.get('username') or not data.get('name'):
            return jsonify({'error': 'Username dan nama harus diisi'}), 400
        
        # Generate password random
        password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Cek apakah username sudah ada
        cursor.execute('SELECT id FROM teachers WHERE username = ?', (data['username'],))
        if cursor.fetchone():
            conn.close()
            return jsonify({'error': f'Username "{data["username"]}" sudah digunakan'}), 400
        
        cursor.execute('''
            INSERT INTO teachers (username, password, name, email)
            VALUES (?, ?, ?, ?)
        ''', (data['username'], password, data['name'], data.get('email', '')))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'password': password,
            'message': f'Guru {data["username"]} berhasil ditambahkan'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/reset-password-guru/<username>', methods=['POST'])
def reset_password_guru(username):
    """Reset password guru"""
    try:
        # Generate password random
        new_password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Cek apakah guru ada
        cursor.execute('SELECT id FROM teachers WHERE username = ?', (username,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'error': f'Guru dengan username "{username}" tidak ditemukan'}), 404
        
        cursor.execute('''
            UPDATE teachers SET password = ? WHERE username = ?
        ''', (new_password, username))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'new_password': new_password,
            'message': f'Password untuk {username} berhasil direset'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/guru/<username>', methods=['DELETE'])
def hapus_guru(username):
    """Hapus guru (kecuali admin)"""
    try:
        if username == 'admin':
            return jsonify({'error': 'Tidak dapat menghapus akun admin utama'}), 400
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Cek apakah guru ada
        cursor.execute('SELECT id FROM teachers WHERE username = ?', (username,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'error': f'Guru dengan username "{username}" tidak ditemukan'}), 404
        
        cursor.execute('DELETE FROM teachers WHERE username = ?', (username,))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': f'Guru {username} berhasil dihapus'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API KELAS =============
@app.route('/api/kelas', methods=['GET'])
def get_kelas():
    """Ambil semua kelas yang terdaftar"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT DISTINCT class FROM students 
            WHERE class IS NOT NULL AND class != ''
            ORDER BY class
        ''')
        kelas = cursor.fetchall()
        conn.close()
        
        result = [k[0] for k in kelas]
        return jsonify(result)
    except Exception as e:
        print("Error in /api/kelas:", str(e))
        return jsonify([])

# ============= API PAKET KELAS (UPDATED) =============
@app.route('/api/paket/<int:paket_id>/kelas', methods=['GET'])
def get_paket_kelas(paket_id):
    """Ambil kelas yang diizinkan untuk paket tertentu"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Cek akses_kelas di paket_quiz
        cursor.execute('SELECT akses_kelas FROM paket_quiz WHERE id = ?', (paket_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result and result[0]:
            if result[0] == 'semua':
                return jsonify(['semua'])
            else:
                return jsonify(result[0].split(','))
        return jsonify([])  # Return empty list for NULL (belum di-assign)
    except Exception as e:
        print("Error in /api/paket/kelas:", str(e))
        return jsonify([])

@app.route('/api/paket/<int:paket_id>/kelas', methods=['POST'])
def update_paket_kelas(paket_id):
    """Update kelas yang diizinkan untuk paket"""
    try:
        data = request.json
        kelas_list = data.get('kelas', [])
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        if not kelas_list:
            # KOSONG = Tidak ada kelas yang dicentang
            # Set akses_kelas = NULL (belum di-assign)
            cursor.execute('''
                UPDATE paket_quiz SET akses_kelas = NULL WHERE id = ?
            ''', (paket_id,))
            
            # Hapus semua data di tabel paket_kelas
            cursor.execute('DELETE FROM paket_kelas WHERE paket_id = ?', (paket_id,))
            
            message = "Quiz tidak akan tampil ke kelas manapun (belum di-assign)"
            
        elif 'semua' in kelas_list:
            # CENTANG "SEMUA KELAS" = akses untuk semua kelas
            cursor.execute('''
                UPDATE paket_quiz SET akses_kelas = 'semua' WHERE id = ?
            ''', (paket_id,))
            
            # Hapus data lama di tabel paket_kelas
            cursor.execute('DELETE FROM paket_kelas WHERE paket_id = ?', (paket_id,))
            
            message = "Quiz akan tampil untuk SEMUA kelas"
            
        else:
            # BEBERAPA KELAS DICENTANG = simpan sebagai string dipisah koma
            akses_kelas = ','.join(kelas_list)
            cursor.execute('''
                UPDATE paket_quiz SET akses_kelas = ? WHERE id = ?
            ''', (akses_kelas, paket_id))
            
            # Hapus data lama di tabel paket_kelas
            cursor.execute('DELETE FROM paket_kelas WHERE paket_id = ?', (paket_id,))
            
            # Insert data baru
            for kelas in kelas_list:
                cursor.execute('''
                    INSERT OR IGNORE INTO paket_kelas (paket_id, kelas)
                    VALUES (?, ?)
                ''', (paket_id, kelas))
            
            message = f"Quiz akan tampil untuk kelas: {', '.join(kelas_list)}"
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': message,
            'akses_kelas': None if not kelas_list else ('semua' if 'semua' in kelas_list else akses_kelas)
        })
    except Exception as e:
        print("Error in update_paket_kelas:", str(e))
        return jsonify({'error': str(e)}), 400

# ============= API QUIZ UNTUK SISWA (UPDATED) =============
@app.route('/api/quiz-untuk-siswa', methods=['POST'])
def get_quiz_untuk_siswa():
    """Ambil paket quiz yang boleh diakses siswa berdasarkan kelasnya"""
    try:
        data = request.json
        kelas_siswa = data.get('kelas')
        
        if not kelas_siswa:
            return jsonify([])
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Hanya tampilkan paket yang:
        # 1. Active
        # 2. akses_kelas IS NOT NULL (sudah di-assign)
        # 3. Sesuai dengan kelas siswa
        cursor.execute('''
            SELECT p.id, p.nama_paket, p.deskripsi, p.waktu, 
                   COUNT(q.id) as jumlah_soal
            FROM paket_quiz p
            LEFT JOIN questions q ON p.id = q.paket_id
            WHERE p.is_active = 1 
            AND p.akses_kelas IS NOT NULL  -- HANYA YANG SUDAH DI-ASSIGN
            AND (
                p.akses_kelas = 'semua' 
                OR p.akses_kelas LIKE ? 
                OR p.akses_kelas = ?
            )
            GROUP BY p.id
            ORDER BY p.created_at DESC
        ''', (f'%{kelas_siswa}%', kelas_siswa))
        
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
        
        return jsonify(result)
    except Exception as e:
        print("Error in /api/quiz-untuk-siswa:", str(e))
        return jsonify([])

# ============= API STATISTIK KELAS =============
@app.route('/api/kelas-statistik', methods=['GET'])
def get_kelas_statistik():
    """Ambil statistik per kelas"""
    try:
        conn = sqlite3.connect('quiz.db')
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
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============= API HAPUS KELAS =============
@app.route('/api/kelas/<path:nama_kelas>/hapus', methods=['DELETE'])
def hapus_kelas(nama_kelas):
    """Hapus semua siswa dalam suatu kelas"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Hapus semua siswa dengan kelas tersebut
        cursor.execute('DELETE FROM students WHERE class = ?', (nama_kelas,))
        jumlah = cursor.rowcount
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': f'✅ Berhasil menghapus {jumlah} siswa dari kelas {nama_kelas}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API UBAH NAMA KELAS =============
@app.route('/api/kelas/<path:nama_kelas_lama>/ubah', methods=['PUT'])
def ubah_nama_kelas(nama_kelas_lama):
    """Ubah nama kelas untuk semua siswa di kelas tersebut"""
    try:
        data = request.json
        nama_kelas_baru = data.get('nama_kelas_baru')
        
        if not nama_kelas_baru:
            return jsonify({'error': 'Nama kelas baru harus diisi'}), 400
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Update semua siswa di kelas lama ke kelas baru
        cursor.execute('''
            UPDATE students 
            SET class = ? 
            WHERE class = ?
        ''', (nama_kelas_baru, nama_kelas_lama))
        
        jumlah = cursor.rowcount
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': f'✅ Berhasil mengubah {jumlah} siswa dari kelas "{nama_kelas_lama}" ke "{nama_kelas_baru}"'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API PINDAHKAN SEMUA SISWA =============
@app.route('/api/kelas/<path:nama_kelas>/pindah', methods=['POST'])
def pindahkan_siswa_dari_kelas(nama_kelas):
    """Pindahkan semua siswa ke kelas lain"""
    try:
        data = request.json
        kelas_baru = data.get('kelas_baru')
        
        if not kelas_baru:
            return jsonify({'error': 'Kelas tujuan harus diisi'}), 400
        
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE students 
            SET class = ? 
            WHERE class = ?
        ''', (kelas_baru, nama_kelas))
        
        jumlah = cursor.rowcount
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': f'✅ Berhasil memindahkan {jumlah} siswa dari "{nama_kelas}" ke "{kelas_baru}"'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= API HAPUS SISWA INDIVIDUAL =============
@app.route('/api/siswa/<siswa_id>', methods=['DELETE'])
def hapus_siswa_individual(siswa_id):
    """Hapus satu siswa berdasarkan student_id"""
    try:
        conn = sqlite3.connect('quiz.db')
        cursor = conn.cursor()
        
        # Ambil nama siswa untuk pesan
        cursor.execute('SELECT name FROM students WHERE student_id = ?', (siswa_id,))
        result = cursor.fetchone()
        nama_siswa = result[0] if result else 'Siswa'
        
        cursor.execute('DELETE FROM students WHERE student_id = ?', (siswa_id,))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': f'✅ Berhasil menghapus {nama_siswa}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============= INISIALISASI DATABASE =============

def init_database():
    """Buat database jika belum ada"""
    conn = sqlite3.connect('quiz.db')
    cursor = conn.cursor()
    
    # Tabel paket_quiz (dengan akses_kelas)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS paket_quiz (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_paket TEXT NOT NULL,
            deskripsi TEXT,
            waktu INTEGER DEFAULT 60,
            akses_kelas TEXT DEFAULT 'semua',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Tabel paket_kelas (relasi many-to-many)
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
    
    # Tabel students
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
    
    # Tabel teachers (dengan email dan created_at)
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
    
    # Tabel questions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paket_id INTEGER DEFAULT 1,
            number INTEGER NOT NULL,
            tipe_soal TEXT NOT NULL DEFAULT 'multiple_choice',
            section TEXT NOT NULL,
            question TEXT NOT NULL,
            options TEXT,
            correct_answer TEXT,
            points INTEGER DEFAULT 10,
            audio_url TEXT,
            image_url TEXT,
            explanation TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (paket_id) REFERENCES paket_quiz (id)
        )
    ''')
    
    # Tabel hasil_quiz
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
    
    # Tabel jawaban_siswa
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jawaban_siswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hasil_id INTEGER NOT NULL,
            soal_id INTEGER NOT NULL,
            jawaban TEXT,
            is_correct BOOLEAN DEFAULT 0,
            points_earned INTEGER DEFAULT 0,
            FOREIGN KEY (hasil_id) REFERENCES hasil_quiz (id) ON DELETE CASCADE,
            FOREIGN KEY (soal_id) REFERENCES questions (id)
        )
    ''')
    
    # Insert default teacher
    cursor.execute('''
        INSERT OR IGNORE INTO teachers (username, password, name, email)
        VALUES (?, ?, ?, ?)
    ''', ('admin', 'admin123', 'Administrator', 'admin@quiz.com'))
    
    # Insert contoh paket dengan akses_kelas
    cursor.execute('''
        INSERT OR IGNORE INTO paket_quiz (id, nama_paket, deskripsi, waktu, akses_kelas)
        VALUES 
        (1, 'UTS Mandarin Kelas X', 'Ujian Tengah Semester - Untuk semua kelas', 90, 'semua'),
        (2, 'UAS Mandarin Kelas X', 'Ujian Akhir Semester - Khusus X-A dan X-B', 120, 'X-A,X-B'),
        (3, 'Quiz Harian 1', 'Vocabulary dasar - Khusus X-A', 30, 'X-A'),
        (4, 'Latihan Listening', 'Soal listening dengan audio - Semua kelas', 45, 'semua'),
        (5, 'Paket Writing', 'Latihan menulis hanzi - Khusus XI-A', 60, 'XI-A')
    ''')
    
    # Insert contoh siswa
    cursor.execute('''
        INSERT OR IGNORE INTO students (student_id, name, class, password, is_active)
        VALUES 
        ('S123456', 'Budi Santoso', 'X-A', 'budi123', 1),
        ('S123457', 'Siti Aminah', 'X-A', 'siti123', 1),
        ('S123458', 'Ahmad Fauzi', 'X-B', 'ahmad123', 1),
        ('S123459', 'Dewi Lestari', 'X-B', 'dewi123', 1),
        ('S123460', 'Rizki Pratama', 'XI-A', 'rizki123', 1),
        ('S123461', 'Maya Sari', 'XI-A', 'maya123', 1)
    ''')
    
    # Insert contoh soal
    soal_contoh = [
        (1, 1, 'multiple_choice', 'Listening', 'Apa arti dari "你好"?', 
         json.dumps(['Halo', 'Terima kasih', 'Selamat tinggal', 'Maaf']), 
         json.dumps(0), 10, None, None, None),
        (1, 2, 'multiple_choice', 'Reading', 'Apa arti dari "谢谢"?', 
         json.dumps(['Halo', 'Terima kasih', 'Sama-sama', 'Permisi']), 
         json.dumps(1), 10, None, None, None),
        (1, 3, 'true_false', 'Reading', 'Bahasa Mandarin menggunakan huruf Kanji?', 
         json.dumps([]), json.dumps(True), 10, None, None, None),
        (1, 4, 'multi_select', 'Writing', 'Pilih hanzi yang termasuk angka:', 
         json.dumps(['一 (satu)', '二 (dua)', '人 (orang)', '三 (tiga)']), 
         json.dumps([0,1,3]), 10, None, None, None),
    ]
    
    for s in soal_contoh:
        cursor.execute('''
            INSERT OR IGNORE INTO questions 
            (paket_id, number, tipe_soal, section, question, options, correct_answer, points, audio_url, image_url, explanation)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', s)
    
    # Insert contoh hasil quiz
    hasil_contoh = [
        (1, 'S123456', 'Budi Santoso', 'X-A', 80, 100, 80),
        (1, 'S123457', 'Siti Aminah', 'X-A', 90, 100, 90),
        (2, 'S123458', 'Ahmad Fauzi', 'X-B', 75, 100, 75),
        (1, 'S123459', 'Dewi Lestari', 'X-B', 85, 100, 85),
        (2, 'S123460', 'Rizki Pratama', 'XI-A', 70, 100, 70),
    ]
    
    for h in hasil_contoh:
        cursor.execute('''
            INSERT OR IGNORE INTO hasil_quiz (paket_id, siswa_id, siswa_nama, siswa_kelas, skor, max_skor, persentase)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', h)
    
    conn.commit()
    conn.close()
    print("✅ Database initialized with all features (including kelas access)!")

# ============= JALANKAN APLIKASI =============

if __name__ == '__main__':
    # Buat database jika belum ada
    if not os.path.exists('quiz.db'):
        init_database()
        print("✅ Database created!")
    else:
        print("📁 Database sudah ada, melanjutkan...")
    
    print("=" * 60)
    print("🚀 SERVER QUIZ MANDARIN SIAP DIJALANKAN!")
    print("=" * 60)
    print("🌐 Buka browser: http://localhost:5000")
    print("👨‍🏫 Login Guru: http://localhost:5000/login-guru")
    print("📦 Kelola Paket: http://localhost:5000/teacher/paket-quiz")
    print("👥 Kelola Siswa: http://localhost:5000/teacher/siswa")
    print("👨‍🏫 Kelola Guru: http://localhost:5000/teacher/kelola-guru")
    print("📊 Laporan Nilai: http://localhost:5000/teacher/laporan")
    print("📝 Kelola Soal: http://localhost:5000/teacher/soal/[id_paket]")
    print("=" * 60)
    
    app.run(debug=True, port=5000)