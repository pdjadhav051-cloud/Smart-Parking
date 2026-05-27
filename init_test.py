import os
import sys

# Remove old database
db_file = "Ananya.db"
if os.path.exists(db_file):
    os.remove(db_file)
    print(f"✓ Deleted old {db_file}")

# Import app and trigger initialization
from app import app, init_db

# Initialize database manually
try:
    init_db()
    print("✓ Database initialized successfully")
except Exception as e:
    print(f"✗ Error initializing database: {e}")
    sys.exit(1)

# Verify tables exist
import sqlite3
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("\n" + "=" * 50)
print("TABLES CREATED:")
print("=" * 50)
for table in tables:
    print(f"  ✓ {table[0]}")

# Check row counts
print("\n" + "=" * 50)
print("DATA IN TABLES:")
print("=" * 50)
for table_name in ["users", "bookings", "parking_locations", "user_operations"]:
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"  {table_name}: {count} rows")
    except Exception as e:
        print(f"  {table_name}: ERROR - {e}")

# Check admin user
print("\n" + "=" * 50)
print("ADMIN USER:")
print("=" * 50)
cursor.execute("SELECT id, name, email, role FROM users WHERE role='admin'")
admin = cursor.fetchone()
if admin:
    print(f"  ID: {admin[0]}")
    print(f"  Name: {admin[1]}")
    print(f"  Email: {admin[2]}")
    print(f"  Role: {admin[3]}")
else:
    print("  No admin user found!")

# Check parking locations
print("\n" + "=" * 50)
print("PARKING LOCATIONS SAMPLE:")
print("=" * 50)
cursor.execute("SELECT id, name, city FROM parking_locations LIMIT 5")
locations = cursor.fetchall()
if locations:
    for loc in locations:
        print(f"  {loc[0]}: {loc[1]} ({loc[2]})")
else:
    print("  No parking locations found!")

conn.close()
print("\n" + "=" * 50)
print("✓ Database is ready for use!")
