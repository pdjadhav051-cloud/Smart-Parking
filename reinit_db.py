import os
import sys
import sqlite3

# Remove old database
db_file = "Ananya.db"
if os.path.exists(db_file):
    try:
        os.remove(db_file)
        print(f"✓ Deleted old {db_file}")
    except Exception as e:
        print(f"✗ Cannot delete {db_file}: {e}")
        print("  (The file may be locked. Please close any applications using it.)")
        sys.exit(1)

# Now import and initialize
print("Initializing database...")
from app import init_db

try:
    init_db()
    print("✓ Database initialized successfully\n")
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

# Verify
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = [t[0] for t in cursor.fetchall()]

print("=" * 50)
print("✓ TABLES CREATED:")
for table in tables:
    print(f"  • {table}")

print("\n" + "=" * 50)
print("✓ DATA IN TABLES:")
for table_name in ["users", "bookings", "parking_locations", "user_operations"]:
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f"  • {table_name}: {count} rows")

print("\n" + "=" * 50)
print("✓ ADMIN USER (for login):")
cursor.execute("SELECT email, password FROM users WHERE role='admin' LIMIT 1")
admin = cursor.fetchone()
if admin:
    print(f"  Email: {admin[0]}")
    print(f"  Password: {admin[1]}")

print("\n" + "=" * 50)
print("✓ PARKING LOCATIONS (Sample):")
cursor.execute("SELECT id, name, city FROM parking_locations LIMIT 3")
for loc in cursor.fetchall():
    print(f"  • {loc[0]}: {loc[1]} ({loc[2]})")

conn.close()
print("\n" + "=" * 50)
print("✓✓✓ Database ready! Your DB Browser should now show data.")
