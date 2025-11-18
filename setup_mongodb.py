"""
Setup MongoDB for Attendance System
Run this after connecting MongoDB Compass to localhost:27017
"""
from pymongo import MongoClient
from datetime import datetime
import bcrypt

# Connect to MongoDB
client = MongoClient('mongodb://localhost:27017/')
db = client['attendance_system']

print("🔧 Setting up MongoDB database...")

# Create collections
collections = ['students', 'sessions', 'attendance', 'users']
for collection_name in collections:
    if collection_name not in db.list_collection_names():
        db.create_collection(collection_name)
        print(f"✅ Created collection: {collection_name}")
    else:
        print(f"ℹ️  Collection already exists: {collection_name}")

# Create indexes for better performance
print("\n📊 Creating indexes...")
db.students.create_index('roll_number', unique=True)
db.students.create_index('email', unique=True)
db.users.create_index('email', unique=True)
db.sessions.create_index('start_time')
db.attendance.create_index([('session_id', 1), ('student_id', 1)], unique=True)
print("✅ Indexes created")

# Create default admin and professor users
print("\n👤 Creating default users...")
admin_password = bcrypt.hashpw('Admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
prof_password = bcrypt.hashpw('Prof123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

users = [
    {
        '_id': '1',
        'username': 'admin',
        'email': 'admin@attendance.system',
        'password_hash': admin_password,
        'role': 'admin',
        'department': 'Administration',
        'is_active': True,
        'created_at': datetime.utcnow()
    },
    {
        '_id': '2',
        'username': 'Dr. Smith',
        'email': 'professor@university.edu',
        'password_hash': prof_password,
        'role': 'professor',
        'department': 'Computer Science',
        'is_active': True,
        'created_at': datetime.utcnow()
    }
]

for user in users:
    try:
        db.users.insert_one(user)
        print(f"✅ Created user: {user['email']}")
    except Exception as e:
        if 'duplicate key' in str(e):
            print(f"ℹ️  User already exists: {user['email']}")
        else:
            print(f"❌ Error creating user {user['email']}: {e}")

print("\n✅ MongoDB setup complete!")
print("\n📋 Login Credentials:")
print("   Admin:     admin@attendance.system / Admin123")
print("   Professor: professor@university.edu / Prof123")
print("\n🎯 You can now view the data in MongoDB Compass!")
print("   Database: attendance_system")
print("   Collections: students, sessions, attendance, users")
