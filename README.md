# 🎓 Smart Attendance System

A complete face recognition-based attendance management system with dual interfaces: Professor Dashboard for administration and Student Tracker for attendance marking.

## 🌟 Features

### Professor Dashboard (React Web App)
- 👤 **Student Management**: Add students with 5 photos for face recognition training
- 📅 **Session Management**: Create and manage class sessions
- 📊 **Reports**: View attendance statistics and export data
- 🔐 **Secure Authentication**: JWT-based login system

### Student Attendance Tracker (Kiosk Interface)
- 📸 **Photo Capture**: One-click attendance marking via webcam
- 🤖 **Face Recognition**: AI-powered student identification
- 📋 **Session Selection**: Choose which class to mark attendance for
- ✅ **Real-time Feedback**: Instant confirmation with confidence scores

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 16+
- MongoDB (optional)
- Webcam

### Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install React dependencies
cd smart-attend-main
npm install
cd ..

# Setup MongoDB (optional)
python setup_mongodb.py
```

### Running

**Windows - All-in-One:**
```powershell
.\start_all.ps1
```

**Manual:**
```bash
# Terminal 1 - Backend
python -m uvicorn api.main:app --reload --port 8000

# Terminal 2 - Professor Dashboard
cd smart-attend-main && npm run dev

# Terminal 3 - Student Tracker
python run_tracker.py
```

### Access
- **Professor Dashboard**: http://localhost:8080
- **Student Tracker**: http://localhost:3000/student-tracker-v2.html
- **API Docs**: http://localhost:8000/api/docs

### Login
- **Admin**: admin@attendance.system / Admin123
- **Professor**: professor@university.edu / Prof123

## 🔧 Configuration

Switch database in `api/main.py`:
```python
USE_MONGODB = True   # MongoDB
USE_MONGODB = False  # SQLite (default)
```

## 🛠️ Tech Stack

- **Backend**: FastAPI, DeepFace, SQLAlchemy/MongoDB
- **Frontend**: React, TypeScript, Vite, shadcn/ui
- **AI**: Facenet512 (512-dim embeddings)

## 📖 Usage

1. **Add Students**: Dashboard → Students → Add (capture 5 photos)
2. **Create Session**: Dashboard → Sessions → Create
3. **Mark Attendance**: Tracker → Capture Photo → Select Session
4. **View Reports**: Dashboard → Reports

## 📝 License

MIT License
