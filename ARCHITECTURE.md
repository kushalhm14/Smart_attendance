# Smart Attendance System - Architecture Document
**Version:** 2.0  
**Date:** November 16, 2025  
**Status:** Production-Ready Design

---

## 🎯 System Overview

### Two-Interface Design:
1. **Professor Dashboard** - Student management, class sessions, reports, system configuration
2. **Attendance Kiosk** - Student-facing interface for real-time face scanning and attendance marking

### Core Security & Privacy Principles:
- **Liveness Detection** - Anti-spoofing with blink detection, texture analysis
- **Consent Management** - Explicit opt-in with signed agreements
- **Data Encryption** - Face embeddings encrypted at rest, TLS for transport
- **Audit Logging** - All sensitive operations logged with user/timestamp
- **RBAC** - Role-based access control (Admin, Professor, Viewer)

---

## 🏗️ Enhanced Architecture

### Technology Stack

#### Backend:
- **Python 3.10+** - Core application
- **FastAPI** - REST API framework (async, high performance)
- **SQLAlchemy 2.0** - ORM with async support
- **Alembic** - Database migrations
- **PostgreSQL** - Production database (SQLite for dev)
- **Redis** - Caching & session management

#### Face Recognition:
- **InsightFace (ArcFace)** - High-accuracy face recognition (replaces dlib)
- **MTCNN** - Robust multi-stage face detection
- **FAISS** - Efficient similarity search (Facebook AI)
- **OpenCV** - Image processing & liveness detection

#### GUI:
- **PyQt6** - Modern, cross-platform GUI
- **PyQtGraph** - Real-time charts and analytics

#### Security:
- **Passlib + bcrypt** - Password hashing
- **PyJWT** - JWT authentication
- **cryptography** - AES encryption for embeddings
- **python-dotenv** - Environment variable management

#### DevOps:
- **Docker + Docker Compose** - Containerization
- **pytest** - Testing framework
- **GitHub Actions** - CI/CD pipeline
- **Prometheus + Grafana** - Monitoring (optional)

---

## 📊 Enhanced Database Schema

### Tables:

#### 1. **users** (Authentication & Authorization)
```sql
- id: UUID PRIMARY KEY
- username: VARCHAR(100) UNIQUE NOT NULL
- email: VARCHAR(255) UNIQUE NOT NULL
- password_hash: VARCHAR(255) NOT NULL
- role: ENUM('admin', 'professor', 'viewer') NOT NULL
- department: VARCHAR(100)
- is_active: BOOLEAN DEFAULT TRUE
- last_login: TIMESTAMP
- created_at: TIMESTAMP DEFAULT NOW()
- updated_at: TIMESTAMP DEFAULT NOW()
```

#### 2. **students** (Student Information)
```sql
- id: UUID PRIMARY KEY
- roll_number: VARCHAR(50) UNIQUE NOT NULL
- name: VARCHAR(200) NOT NULL
- email: VARCHAR(255)
- department: VARCHAR(100)
- class: VARCHAR(50)
- enrollment_date: DATE
- photo_path: VARCHAR(500)
- consent_given: BOOLEAN DEFAULT FALSE
- consent_date: TIMESTAMP
- embedding_version: VARCHAR(20)
- is_active: BOOLEAN DEFAULT TRUE
- created_by: UUID (FK -> users.id)
- created_at: TIMESTAMP DEFAULT NOW()
- updated_at: TIMESTAMP DEFAULT NOW()

INDEXES: roll_number, department, class, is_active
```

#### 3. **face_embeddings** (Encrypted Face Encodings)
```sql
- id: UUID PRIMARY KEY
- student_id: UUID NOT NULL (FK -> students.id)
- embedding_vector: BYTEA NOT NULL (encrypted 512-d vector)
- embedding_hash: VARCHAR(64) (SHA256 for deduplication)
- model_version: VARCHAR(50) NOT NULL
- image_quality_score: FLOAT
- capture_angle: VARCHAR(20) (frontal, left, right, up, down)
- created_at: TIMESTAMP DEFAULT NOW()

INDEXES: student_id, model_version
UNIQUE: (student_id, embedding_hash)
```

#### 4. **class_sessions** (Class Schedule)
```sql
- id: UUID PRIMARY KEY
- course_code: VARCHAR(50) NOT NULL
- course_name: VARCHAR(200) NOT NULL
- professor_id: UUID (FK -> users.id)
- department: VARCHAR(100)
- session_date: DATE NOT NULL
- start_time: TIME NOT NULL
- end_time: TIME NOT NULL
- location: VARCHAR(200)
- status: ENUM('scheduled', 'ongoing', 'completed', 'cancelled')
- created_at: TIMESTAMP DEFAULT NOW()

INDEXES: professor_id, session_date, course_code
```

#### 5. **attendance_records** (Attendance Data)
```sql
- id: UUID PRIMARY KEY
- student_id: UUID NOT NULL (FK -> students.id)
- class_session_id: UUID NOT NULL (FK -> class_sessions.id)
- marked_at: TIMESTAMP NOT NULL
- confidence_score: FLOAT NOT NULL
- liveness_score: FLOAT NOT NULL
- liveness_passed: BOOLEAN NOT NULL
- camera_id: VARCHAR(100)
- frame_snapshot_path: VARCHAR(500) (evidence)
- status: ENUM('present', 'late', 'absent', 'disputed')
- marked_by: ENUM('auto', 'manual') DEFAULT 'auto'
- disputed: BOOLEAN DEFAULT FALSE
- dispute_reason: TEXT
- dispute_resolved_by: UUID (FK -> users.id)
- created_at: TIMESTAMP DEFAULT NOW()

INDEXES: student_id, class_session_id, marked_at
UNIQUE: (student_id, class_session_id) -- One attendance per session
```

#### 6. **audit_logs** (Security & Compliance)
```sql
- id: UUID PRIMARY KEY
- user_id: UUID (FK -> users.id)
- action: VARCHAR(100) NOT NULL (e.g., 'student_added', 'attendance_marked')
- target_type: VARCHAR(50) (e.g., 'student', 'attendance')
- target_id: UUID
- ip_address: INET
- details: JSONB (structured metadata)
- timestamp: TIMESTAMP DEFAULT NOW()

INDEXES: user_id, action, timestamp
```

#### 7. **system_config** (Application Settings)
```sql
- key: VARCHAR(100) PRIMARY KEY
- value: TEXT NOT NULL
- description: TEXT
- updated_by: UUID (FK -> users.id)
- updated_at: TIMESTAMP DEFAULT NOW()

EXAMPLES:
- recognition_threshold: 0.6
- liveness_threshold: 0.8
- max_images_per_student: 10
- attendance_late_threshold: 15 (minutes)
```

#### 8. **cameras** (Multi-Camera Support)
```sql
- id: UUID PRIMARY KEY
- name: VARCHAR(100) NOT NULL
- location: VARCHAR(200)
- camera_url: VARCHAR(500) (RTSP/HTTP stream)
- is_active: BOOLEAN DEFAULT TRUE
- last_seen: TIMESTAMP
```

---

## 🔒 Security Architecture

### 1. Authentication Flow:
```
Login → Verify credentials → Generate JWT token → Store in secure session
```

### 2. Face Embedding Encryption:
```python
# Encrypt face embeddings using AES-256-GCM
Key derivation: PBKDF2 with 100,000 iterations
Salt: Per-student unique salt stored separately
```

### 3. TLS/HTTPS:
- All API communication over HTTPS
- Self-signed cert for dev, Let's Encrypt for production

### 4. Consent Workflow:
1. Show privacy policy on student registration
2. Require explicit checkbox + digital signature
3. Store consent timestamp and version
4. Allow consent withdrawal → auto-delete all data

### 5. Data Retention:
- Face embeddings: Delete after graduation + 1 year
- Attendance records: Keep for 7 years (compliance)
- Audit logs: Keep for 5 years

---

## 🧠 Face Recognition Pipeline (Liveness-First)

### Registration Flow:
```
1. Capture image → 2. Quality check → 3. Face detection → 
4. Liveness check → 5. Face alignment → 6. Generate embedding → 
7. Encrypt → 8. Store in FAISS index + DB
```

### Attendance Flow:
```
1. Camera feed → 2. Face detection → 3. Liveness detection →
4. If live: Extract embedding → 5. FAISS search (k-NN) →
6. Verify threshold → 7. Check duplicate → 8. Mark attendance →
9. Update UI + Log
```

### Liveness Detection Methods:
- **Blink Detection** - Eye aspect ratio (EAR) analysis
- **Texture Analysis** - LBP histogram comparison (photo vs. real)
- **Head Movement** - Prompt user to turn head
- **Optional:** IR/Depth sensor integration

---

## 📁 Final Directory Structure

```
Smart_Attendance_System/
│
├── api/                           # REST API (FastAPI)
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry
│   ├── routes/
│   │   ├── auth.py               # Login, logout, token refresh
│   │   ├── students.py           # CRUD for students
│   │   ├── attendance.py         # Attendance operations
│   │   ├── classes.py            # Class session management
│   │   └── reports.py            # Analytics & exports
│   ├── dependencies.py            # Auth dependencies
│   └── middleware.py              # CORS, logging, rate limiting
│
├── services/                      # Business logic layer
│   ├── __init__.py
│   ├── face_service.py           # Face detection/recognition
│   ├── liveness_service.py       # Anti-spoofing
│   ├── training_service.py       # FAISS index management
│   ├── attendance_service.py     # Attendance logic
│   └── encryption_service.py     # Encryption/decryption
│
├── database/                      # Database layer
│   ├── __init__.py
│   ├── connection.py             # DB connection pooling
│   ├── models.py                 # SQLAlchemy ORM models
│   └── repositories/             # Data access layer
│       ├── student_repo.py
│       ├── attendance_repo.py
│       └── user_repo.py
│
├── migrations/                    # Alembic migrations
│   ├── versions/
│   └── env.py
│
├── gui/                           # PyQt6 GUI
│   ├── __init__.py
│   ├── professor/                # Professor Dashboard
│   │   ├── main_window.py
│   │   ├── student_management.py
│   │   ├── image_capture.py
│   │   ├── class_management.py
│   │   ├── reports.py
│   │   └── settings.py
│   ├── kiosk/                    # Attendance Kiosk
│   │   ├── attendance_window.py
│   │   └── camera_widget.py
│   ├── components/               # Reusable widgets
│   │   ├── data_table.py
│   │   ├── camera_preview.py
│   │   └── charts.py
│   └── assets/
│       ├── styles/
│       └── icons/
│
├── utils/                         # Utilities
│   ├── __init__.py
│   ├── logger.py                 # Structured logging
│   ├── validators.py             # Input validation
│   ├── crypto.py                 # Encryption helpers
│   ├── image_quality.py          # Image quality checks
│   └── export.py                 # CSV/Excel/PDF export
│
├── models/                        # ML models & FAISS index
│   ├── face_detector/            # MTCNN weights
│   ├── face_recognizer/          # ArcFace model
│   ├── liveness_detector/        # Anti-spoof model
│   └── faiss_index/              # FAISS index files
│       ├── index.faiss
│       └── metadata.json
│
├── data/                          # Data storage
│   ├── student_images/           # Original images (organized by ID)
│   ├── frame_snapshots/          # Attendance evidence
│   └── exports/                  # Generated reports
│
├── config/                        # Configuration
│   ├── __init__.py
│   ├── settings.py               # Pydantic settings
│   └── logging_config.yaml
│
├── tests/                         # Test suite
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── fixtures/
│
├── deployment/                    # Deployment files
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── docker-compose.prod.yml
│   ├── nginx.conf
│   └── k8s/                      # Kubernetes manifests (optional)
│
├── scripts/                       # Utility scripts
│   ├── init_db.py                # Database initialization
│   ├── backup.py                 # Backup automation
│   └── migrate_data.py           # Data migration
│
├── docs/                          # Documentation
│   ├── API.md
│   ├── PRIVACY_POLICY.md
│   ├── USER_GUIDE.md
│   └── DEPLOYMENT.md
│
├── .env.example                   # Environment variables template
├── .gitignore
├── requirements.txt               # Production dependencies
├── requirements-dev.txt           # Development dependencies
├── pytest.ini
├── alembic.ini
├── docker-compose.yml
├── Makefile
├── README.md
└── LICENSE
```

---

## 🚀 Implementation Roadmap

### Phase 1: Professor Dashboard (Current Focus)
**Weeks 1-3**

#### Sprint 1.1: Foundation (Days 1-5)
- ✅ Set up project structure
- ✅ Configure environment & secrets
- ✅ Initialize database with Alembic
- ✅ Create SQLAlchemy models
- ✅ Implement authentication system

#### Sprint 1.2: Student Management (Days 6-10)
- Student CRUD operations
- Photo upload with quality validation
- Consent workflow
- Data encryption setup

#### Sprint 1.3: Image Capture & Training (Days 11-15)
- Multi-angle image capture
- Real-time quality feedback
- FAISS index creation
- Model versioning

#### Sprint 1.4: Class & Reports (Days 16-21)
- Class session management
- Attendance reports
- Export functionality
- Analytics dashboard

---

### Phase 2: Attendance Kiosk (Weeks 4-5)
- Real-time face detection UI
- Liveness detection integration
- Attendance marking flow
- Multi-face handling

---

### Phase 3: Testing & Hardening (Week 6)
- Unit tests (>80% coverage)
- Integration tests
- Security audit
- Performance optimization

---

### Phase 4: Deployment (Week 7)
- Docker containerization
- CI/CD pipeline
- Documentation
- User training

---

## 🎯 Success Metrics

### Performance:
- Face detection: <100ms per frame
- Recognition: <50ms per query
- Liveness check: <200ms
- Database query: <10ms (indexed)

### Accuracy:
- Face recognition: >98% (with proper training)
- False acceptance rate: <0.1%
- Liveness detection: >95% accuracy

### Scalability:
- Support 10,000+ students
- Handle 5+ concurrent cameras
- 99.5% uptime

---

## 📋 Next Steps

**Ready to proceed?** I'll now start building:

1. ✅ **Project structure setup**
2. ✅ **Database models & migrations**
3. ✅ **Authentication system**
4. → **Professor Dashboard - Student Management UI**

Let's begin! 🚀
