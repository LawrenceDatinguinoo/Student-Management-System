import mysql.connector
from mysql.connector import errorcode
import bcrypt

DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "",
    "database": "student_db",
    "port": 3306
}

INIT_SQL = """
CREATE DATABASE IF NOT EXISTS student_db;
USE student_db;

CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    email VARCHAR(200),
    phone VARCHAR(50),
    dob DATE,
    enrollment_date DATE
);

CREATE TABLE IF NOT EXISTS courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    instructor VARCHAR(150),
    credits INT DEFAULT 3,
    capacity INT DEFAULT 0
);

CREATE TABLE IF NOT EXISTS grades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    numeric_grade FLOAT,
    letter_grade VARCHAR(2),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    UNIQUE KEY u_student_course (student_id, course_id)
);

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);
"""

def connect():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            cfg = DB_CONFIG.copy()
            dbname = cfg.pop("database")
            cnx = mysql.connector.connect(host=cfg["host"], user=cfg["user"], password=cfg["password"], port=cfg.get("port", 3306))
            cursor = cnx.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {dbname}")
            cursor.close()
            cnx.close()
            return mysql.connector.connect(**DB_CONFIG)
        else:
            raise

def init_db():
    conn = connect()
    cursor = conn.cursor()
    for stmt in INIT_SQL.strip().split(";"):
        if stmt.strip():
            cursor.execute(stmt)
    conn.commit()
    cursor.close()
    conn.close()

def add_user(username, password):
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, hashed_password))
    conn.commit()
    cursor.close()
    conn.close()

def authenticate(username, password):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE username = %s", (username,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()

    if result:
        stored_password = result[0]
        if isinstance(stored_password, str):
            stored_password = stored_password.encode('utf-8')
        
        try:
            return bcrypt.checkpw(password.encode('utf-8'), stored_password)
        except Exception as e:
            print(f"Error during password check: {e}")
            return False
    return False

# Students CRUD
def add_student(student_id, name, email=None, phone=None, dob=None, enrollment_date=None):
    conn = connect()
    cursor = conn.cursor()
    sql = "INSERT INTO students (student_id, name, email, phone, dob, enrollment_date) VALUES (%s,%s,%s,%s,%s,%s)"
    cursor.execute(sql, (student_id, name, email, phone, dob, enrollment_date))
    conn.commit()
    lastid = cursor.lastrowid
    cursor.close()
    conn.close()
    return lastid

def update_student(db_id, student_id, name, email=None, phone=None, dob=None, enrollment_date=None):
    conn = connect()
    cursor = conn.cursor()
    sql = "UPDATE students SET student_id=%s, name=%s, email=%s, phone=%s, dob=%s, enrollment_date=%s WHERE id=%s"
    cursor.execute(sql, (student_id, name, email, phone, dob, enrollment_date, db_id))
    conn.commit()
    cursor.close()
    conn.close()

def delete_student(db_id):
    conn = connect()
    cursor = conn.cursor()
    sql = "DELETE FROM students WHERE id=%s"
    cursor.execute(sql, (db_id,))
    conn.commit()
    cursor.close()
    conn.close()

def get_students(search=None):
    conn = connect()
    cursor = conn.cursor(dictionary=True)
    if search:
        sql = "SELECT * FROM students WHERE student_id LIKE %s OR name LIKE %s OR email LIKE %s"
        term = f"%{search}%"
        cursor.execute(sql, (term, term, term))
    else:
        sql = "SELECT * FROM students"
        cursor.execute(sql)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

# Courses CRUD
def add_course(course_code, name, instructor=None, credits=3, capacity=0):
    conn = connect()
    cursor = conn.cursor()
    sql = "INSERT INTO courses (course_code, name, instructor, credits, capacity) VALUES (%s,%s,%s,%s,%s)"
    cursor.execute(sql, (course_code, name, instructor, credits, capacity))
    conn.commit()
    lastid = cursor.lastrowid
    cursor.close()
    conn.close()
    return lastid

def get_courses():
    conn = connect()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM courses")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def delete_course(course_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM courses WHERE id=%s", (course_id,))
    conn.commit()
    cursor.close()
    conn.close()

# Grades
def add_or_update_grade(student_db_id, course_db_id, numeric_grade=None, letter_grade=None):
    conn = connect()
    cursor = conn.cursor()
    sql = """
    INSERT INTO grades (student_id, course_id, numeric_grade, letter_grade)
    VALUES (%s,%s,%s,%s)
    ON DUPLICATE KEY UPDATE numeric_grade=VALUES(numeric_grade), letter_grade=VALUES(letter_grade)
    """
    cursor.execute(sql, (student_db_id, course_db_id, numeric_grade, letter_grade))
    conn.commit()
    cursor.close()
    conn.close()

def get_grades_for_course(course_db_id):
    conn = connect()
    cursor = conn.cursor(dictionary=True)
    sql = """
    SELECT g.id, s.student_id as student_code, s.name as student_name, g.numeric_grade, g.letter_grade, s.id as student_db_id
    FROM grades g
    JOIN students s ON s.id = g.student_id
    WHERE g.course_id = %s
    """
    cursor.execute(sql, (course_db_id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def get_grades_for_student(student_db_id):
    conn = connect()
    cursor = conn.cursor(dictionary=True)
    sql = """
    SELECT g.id, c.course_code, c.name as course_name, g.numeric_grade, g.letter_grade
    FROM grades g
    JOIN courses c ON c.id = g.course_id
    WHERE g.student_id = %s
    """
    cursor.execute(sql, (student_db_id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows