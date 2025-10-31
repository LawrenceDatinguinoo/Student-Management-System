import database
import mysql.connector

# Initialize the database first
try:
    database.init_db()
    print("✅ Database initialized")
except Exception as e:
    print("❌ Error initializing database:", e)

# Delete existing admin user if exists
try:
    conn = database.connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE username = 'admin'")
    conn.commit()
    cursor.close()
    conn.close()
    print("🗑️  Deleted existing admin user (if any)")
except Exception as e:
    print("Note:", e)

# Create a test user
try:
    database.add_user("admin", "admin123")
    print("✅ Test user created successfully!")
    print("   Username: admin")
    print("   Password: admin123")
except Exception as e:
    print("❌ Error creating user:", e)
    print("   User might already exist")