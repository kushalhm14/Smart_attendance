# Smart Attendance System - React + FastAPI Integration

## 🎉 What Changed

Your Smart Attendance System now has:
- ✅ **FastAPI REST API** backend (replaces PyQt6 GUI)
- ✅ **React Frontend** (already created in smart-attend-main/)
- ✅ **RESTful Architecture** (API endpoints for all features)
- ✅ **JWT Authentication** (secure token-based auth)
- ✅ **CORS Enabled** (React can communicate with API)

---

## 📁 New Project Structure

```
Smart_Attendance_system/
├── api/                          # NEW: FastAPI Backend
│   ├── __init__.py
│   ├── main.py                  # FastAPI app entry point
│   └── routes/
│       ├── __init__.py
│       ├── auth.py              # Login, logout, JWT
│       ├── students.py          # Student CRUD
│       ├── sessions.py          # Session management
│       ├── attendance.py        # Attendance marking
│       ├── reports.py           # Reports & analytics
│       └── audit.py             # Audit logs
├── smart-attend-main/            # React Frontend
│   ├── src/
│   │   ├── pages/               # React pages
│   │   ├── components/          # UI components
│   │   ├── lib/api.ts           # API client
│   │   └── types/index.ts       # TypeScript types
│   ├── package.json
│   └── vite.config.ts
├── database/                     # Existing (reused)
├── services/                     # Existing (reused)
├── utils/                        # Existing (reused)
├── gui/                          # OLD: PyQt6 (can delete)
├── photos/                       # Photo storage
└── requirements-api.txt          # NEW: FastAPI dependencies
```

---

## 🚀 Setup Instructions

### 1. Install FastAPI Backend Dependencies

```powershell
# Install new API dependencies
pip install -r requirements-api.txt
```

### 2. Start FastAPI Backend

```powershell
# Run FastAPI server (port 8000)
cd C:\Users\Kushal\OneDrive\Desktop\Smart_Attendance_system
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will run at: **http://localhost:8000**
- API Docs: http://localhost:8000/api/docs
- Health Check: http://localhost:8000/health

### 3. Setup React Frontend

```powershell
# Navigate to React app
cd smart-attend-main

# Install dependencies (if not already)
npm install
# or if using bun:
bun install

# Start React dev server
npm run dev
# or:
bun dev
```

Frontend will run at: **http://localhost:5173**

### 4. Configure API URL

Create `.env` file in `smart-attend-main/`:

```env
VITE_API_URL=http://localhost:8000
```

---

## 🔐 API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `POST /api/auth/refresh` - Refresh token
- `GET /api/auth/me` - Get current user

### Students
- `GET /api/students` - Get all students (with pagination, filters)
- `GET /api/students/{id}` - Get student by ID
- `POST /api/students` - Create student (with photos)
- `DELETE /api/students/{id}` - Delete student

### Sessions
- `GET /api/sessions` - Get all sessions
- `POST /api/sessions` - Create session

### Attendance
- `POST /api/attendance/mark` - Mark attendance (face recognition)
- `GET /api/attendance/session/{id}` - Get session attendance

### Reports
- `GET /api/reports/dashboard` - Dashboard statistics
- `GET /api/reports/student-wise` - Student-wise report
- `POST /api/export/excel` - Export to Excel

### Audit Logs
- `GET /api/audit-logs` - Get audit logs

---

## 🧪 Testing the Integration

### 1. Test Backend API

Open browser: http://localhost:8000/api/docs

Try logging in:
```json
POST /api/auth/login
{
  "email": "admin@attendance.system",
  "password": "Admin123"
}
```

You'll get:
```json
{
  "access_token": "eyJ...",
  "user": {
    "id": "...",
    "name": "admin",
    "email": "admin@attendance.system",
    "role": "ADMIN"
  }
}
```

### 2. Test React Frontend

1. Open http://localhost:5173
2. Login with: `admin@attendance.system` / `Admin123`
3. You should see the dashboard
4. Try adding a student with photos
5. Try marking attendance

---

## 🔄 How It Works

### React → FastAPI Communication

```
React Component
    ↓ (axios HTTP request)
src/lib/api.ts
    ↓ (POST /api/students)
FastAPI Backend (api/routes/students.py)
    ↓ (SQLAlchemy ORM)
SQLite Database
    ↓ (Response)
React Component (updates UI)
```

### Face Recognition Flow

```
React Webcam Component
    ↓ (capture photo → base64)
POST /api/attendance/mark
    ↓ (decode base64 → numpy array)
generate_embedding() (services/)
    ↓ (DeepFace Facenet512)
Compare with stored embeddings
    ↓ (cosine similarity > 0.6)
Mark attendance in database
    ↓ (return student info)
React shows confirmation
```

---

## 📊 Features Comparison

| Feature | PyQt6 (Old) | React + FastAPI (New) |
|---------|-------------|----------------------|
| **Architecture** | Desktop App | Web App (Multi-device) |
| **Frontend** | PyQt6 Widgets | React + shadcn/ui |
| **Backend** | Embedded | FastAPI REST API |
| **Authentication** | Session-based | JWT Tokens |
| **Deployment** | Single machine | Can deploy to cloud |
| **Access** | Local only | Network/Internet |
| **Mobile Support** | ❌ No | ✅ Responsive |
| **API** | ❌ No | ✅ RESTful |
| **Scalability** | Limited | High |

---

## 🗑️ Removing Old PyQt6 Code

Once you've tested and confirmed everything works:

```powershell
# Remove old GUI folder (optional - keep as backup first)
# rm -r gui/
```

The `gui/` folder is now replaced by:
- **Backend**: `api/` folder (FastAPI)
- **Frontend**: `smart-attend-main/` (React)

---

## 🔧 Configuration

### Backend Configuration

Edit `config/settings.py`:
```python
SECRET_KEY = "your-secret-key-here"  # For JWT
API_HOST = "0.0.0.0"
API_PORT = 8000
```

### Frontend Configuration

Edit `smart-attend-main/.env`:
```env
VITE_API_URL=http://localhost:8000
```

For production:
```env
VITE_API_URL=https://your-domain.com
```

---

## 📱 Production Deployment

### Option 1: Same Server
```
├── Backend (FastAPI) → Port 8000
├── Frontend (Build) → Served by FastAPI
└── Database (SQLite or PostgreSQL)
```

Build React:
```powershell
cd smart-attend-main
npm run build
```

Serve from FastAPI:
```python
# In api/main.py
from fastapi.staticfiles import StaticFiles
app.mount("/", StaticFiles(directory="../smart-attend-main/dist", html=True), name="frontend")
```

### Option 2: Separate Servers
```
Frontend (Vercel/Netlify) ← HTTPS → Backend (AWS/Azure) ← → Database (RDS)
```

---

## 🎯 Next Steps

1. ✅ **Start both servers** (Backend + Frontend)
2. ✅ **Test login** with admin credentials
3. ✅ **Add a student** with photos
4. ✅ **Create a session**
5. ✅ **Mark attendance** using kiosk
6. ✅ **Generate reports** and export to Excel

---

## 🐛 Troubleshooting

### CORS Error
- Make sure FastAPI CORS middleware includes your React dev server URL
- Check `allow_origins` in `api/main.py`

### Connection Refused
- Ensure FastAPI backend is running on port 8000
- Check `VITE_API_URL` in React `.env` file

### 401 Unauthorized
- Token expired - try logging in again
- Check JWT secret key matches

### Photos Not Loading
- Verify photos are in `photos/students/` directory
- Check FastAPI static files mount: `/photos`

---

## 📚 Documentation

- **FastAPI Docs**: http://localhost:8000/api/docs
- **React Components**: `smart-attend-main/src/components/`
- **API Client**: `smart-attend-main/src/lib/api.ts`
- **Types**: `smart-attend-main/src/types/index.ts`

---

## ✅ Summary

Your Smart Attendance System is now a **modern web application**:

- 🎨 **Modern UI** - React with shadcn/ui components
- ⚡ **Fast API** - FastAPI with async support
- 🔐 **Secure** - JWT authentication
- 📱 **Responsive** - Works on mobile/tablet
- 🌐 **Scalable** - Can deploy to cloud
- 🔌 **RESTful** - Standard API architecture

**All existing features preserved:**
- ✅ Face recognition (DeepFace)
- ✅ Photo storage
- ✅ Attendance marking
- ✅ Reports & Excel export
- ✅ Student management
- ✅ Session management

**Login and start using!** 🚀

**Credentials**: `admin@attendance.system` / `Admin123`
