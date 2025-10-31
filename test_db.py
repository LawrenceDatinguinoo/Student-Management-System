import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",  # put your XAMPP MySQL password if you have one
        database="student_db"
    )
    print("✅ Connected successfully")
except mysql.connector.Error as e:
    print("❌ MySQL error:", e)