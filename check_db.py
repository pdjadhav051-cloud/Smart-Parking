import sqlite3

# Check database structure
db_file = "Ananya.db"
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("=" * 50)
print("TABLES IN DATABASE:")
print("=" * 50)
for table in tables:
    print(f"  - {table[0]}")

# Check row counts
print("\n" + "=" * 50)
print("DATA IN TABLES:")
print("=" * 50)
for table_name in ["users", "bookings", "parking_locations", "user_operations"]:
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"  {table_name}: {count} rows")
    except:
        print(f"  {table_name}: TABLE NOT FOUND")

# Check if data exists in users table
print("\n" + "=" * 50)
print("SAMPLE USERS:")
print("=" * 50)
cursor.execute("SELECT id, name, email, role FROM users LIMIT 5")
users = cursor.fetchall()
if users:
    for user in users:
        print(f"  ID: {user[0]}, Name: {user[1]}, Email: {user[2]}, Role: {user[3]}")
else:
    print("  No users found")

# Check parking locations
print("\n" + "=" * 50)
print("PARKING LOCATIONS:")
print("=" * 50)
cursor.execute("SELECT COUNT(*) FROM parking_locations")
count = cursor.fetchone()[0]
print(f"  Total: {count}")

cursor.execute("SELECT id, name, city FROM parking_locations LIMIT 3")
locations = cursor.fetchall()
if locations:
    print("  Sample:")
    for loc in locations:
        print(f"    - {loc[0]}: {loc[1]} ({loc[2]})")

conn.close()
print("\n" + "=" * 50)
