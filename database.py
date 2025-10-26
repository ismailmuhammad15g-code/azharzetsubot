import sqlite3
from datetime import datetime

def init_db():
    """تهيئة قاعدة البيانات وإنشاء الجداول"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    
    # جدول المستخدمين
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id INTEGER PRIMARY KEY, name TEXT, email TEXT)''')
    
    # جدول الأدمن
    c.execute('''CREATE TABLE IF NOT EXISTS admins
                 (user_id INTEGER PRIMARY KEY, is_admin INTEGER)''')
    
    # جدول حالة الكتب الدراسية
    c.execute('''CREATE TABLE IF NOT EXISTS books_status
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  message TEXT,
                  updated_at TEXT,
                  updated_by INTEGER)''')
    
    # جدول المكتبة (الكتب والمقالات)
    c.execute('''CREATE TABLE IF NOT EXISTS library
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  title TEXT NOT NULL,
                  description TEXT,
                  file_id TEXT NOT NULL,
                  file_type TEXT,
                  category TEXT,
                  uploader_id INTEGER,
                  uploader_name TEXT,
                  upload_date TEXT,
                  approved INTEGER DEFAULT 0,
                  approved_by INTEGER,
                  downloads INTEGER DEFAULT 0)''')
    
    conn.commit()
    conn.close()

def add_user(user_id, name):
    """إضافة مستخدم جديد إلى قاعدة البيانات"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users (user_id, name) VALUES (?, ?)", (user_id, name))
    conn.commit()
    conn.close()

def is_admin(user_id):
    """التحقق من صلاحيات الأدمن للمستخدم"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute("SELECT is_admin FROM admins WHERE user_id = ?", (user_id,))
    result = c.fetchone()
    conn.close()
    return result[0] == 1 if result else False

def add_admin(user_id):
    """إضافة أدمن جديد"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO admins (user_id, is_admin) VALUES (?, 1)", (user_id,))
    conn.commit()
    conn.close()

def get_all_users():
    """الحصول على جميع المستخدمين لإرسال رسائل جماعية"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute("SELECT user_id FROM users")
    users = [row[0] for row in c.fetchall()]
    conn.close()
    return users

# ========== وظائف حالة الكتب ==========

def set_books_status(message, admin_id):
    """تحديث حالة الكتب"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute("DELETE FROM books_status")
    c.execute("INSERT INTO books_status (message, updated_at, updated_by) VALUES (?, ?, ?)",
              (message, now, admin_id))
    conn.commit()
    conn.close()

def get_books_status():
    """الحصول على آخر حالة للكتب"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute("SELECT message, updated_at FROM books_status ORDER BY id DESC LIMIT 1")
    result = c.fetchone()
    conn.close()
    if result:
        return {"message": result[0], "updated_at": result[1]}
    return None

# ========== وظائف المكتبة ==========

def add_to_library(title, description, file_id, file_type, category, uploader_id, uploader_name, approved=0):
    """إضافة كتاب أو مقال للمكتبة"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute('''INSERT INTO library (title, description, file_id, file_type, category, 
                 uploader_id, uploader_name, upload_date, approved)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
              (title, description, file_id, file_type, category, uploader_id, uploader_name, now, approved))
    conn.commit()
    item_id = c.lastrowid
    conn.close()
    return item_id

def get_library_stats():
    """الحصول على إحصائيات المكتبة"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM library WHERE approved = 1")
    total = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM library WHERE approved = 0")
    pending = c.fetchone()[0]
    conn.close()
    return {"total": total, "pending": pending}

def search_library(keyword):
    """البحث في المكتبة"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute('''SELECT id, title, description, file_id, uploader_name, downloads 
                 FROM library WHERE approved = 1 AND (title LIKE ? OR description LIKE ?)
                 ORDER BY downloads DESC LIMIT 10''',
              (f'%{keyword}%', f'%{keyword}%'))
    results = c.fetchall()
    conn.close()
    return results

def get_library_item(item_id):
    """الحصول على معلومات عنصر من المكتبة"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute("SELECT * FROM library WHERE id = ?", (item_id,))
    result = c.fetchone()
    conn.close()
    return result

def increment_downloads(item_id):
    """زيادة عداد التحميلات"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute("UPDATE library SET downloads = downloads + 1 WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()

def approve_library_item(item_id, admin_id):
    """الموافقة على عنصر في المكتبة"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute("UPDATE library SET approved = 1, approved_by = ? WHERE id = ?", (admin_id, item_id))
    conn.commit()
    conn.close()

def delete_library_item(item_id):
    """حذف عنصر من المكتبة"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute("DELETE FROM library WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()

def get_pending_library_items():
    """الحصول على العناصر بانتظار الموافقة"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute('''SELECT id, title, uploader_name, upload_date 
                 FROM library WHERE approved = 0 ORDER BY upload_date DESC''')
    results = c.fetchall()
    conn.close()
    return results

def get_all_library_items():
    """الحصول على جميع عناصر المكتبة المعتمدة"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute('''SELECT id, title, description, uploader_name, downloads 
                 FROM library WHERE approved = 1 ORDER BY downloads DESC LIMIT 20''')
    results = c.fetchall()
    conn.close()
    return results

def get_user_library_items(user_id):
    """الحصول على كتب مستخدم معين"""
    conn = sqlite3.connect('school_bot.db')
    c = conn.cursor()
    c.execute('''SELECT id, title, description, approved, upload_date, downloads 
                 FROM library WHERE uploader_id = ? ORDER BY upload_date DESC''',
              (user_id,))
    results = c.fetchall()
    conn.close()
    return results
