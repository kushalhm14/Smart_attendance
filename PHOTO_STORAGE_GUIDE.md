# 📸 Photo Storage Guide - Smart Attendance System

## Overview
Your attendance system now stores student photos in **two complementary ways**:

### 1. **Profile Photos** (for display)
- **Location**: `photos/students/ROLLNUMBER/`
- **Files**: `profile.jpg`, `photo_1.jpg`, `photo_2.jpg`, etc.
- **Purpose**: Display in UI, student verification, ID cards

### 2. **Face Embeddings** (for recognition)
- **Location**: Database → `face_embeddings` table
- **Format**: Encrypted 512-dimensional vectors (binary)
- **Purpose**: Fast face matching during attendance

---

## 📁 Where Photos Are Stored

### Folder Structure
```
Smart_Attendance_system/
└── photos/
    └── students/
        ├── R22EI001/
        │   ├── profile.jpg      ← Primary photo (displayed in UI)
        │   ├── photo_1.jpg      ← Training image 1
        │   ├── photo_2.jpg      ← Training image 2
        │   ├── photo_3.jpg      ← Training image 3
        │   ├── photo_4.jpg      ← Training image 4
        │   └── photo_5.jpg      ← Training image 5
        ├── R22EI002/
        │   ├── profile.jpg
        │   └── ...
        └── R22EI003/
            └── ...
```

### What Gets Saved

When you capture 5 photos during student registration:

1. **profile.jpg** - First captured photo → Displayed as thumbnail in Student Management table
2. **photo_1.jpg to photo_5.jpg** - All captured photos → Used for training face recognition model
3. **Face embeddings** - Mathematical representations → Stored encrypted in database for instant matching

---

## 🔍 How It Works

### During Student Registration (Add Student Wizard)

```python
# Step 1: Capture 5 photos with camera
Capture Photo → frame saved to memory list

# Step 2: Save button clicked
For each captured photo:
    1. Save to disk: photos/students/ROLLNUMBER/photo_N.jpg
    2. Generate 512D embedding using DeepFace Facenet512
    3. Encrypt embedding with AES-256-GCM
    4. Store encrypted embedding in database
    5. Link photo_path to student record
```

### During Attendance (Kiosk Mode)

```python
# Face recognition process:
1. Camera captures live frame
2. Generate embedding from live frame
3. Compare with all stored embeddings in database
4. Find best match (cosine similarity)
5. Mark attendance if confidence > 60%
```

**Note**: Original photos are NOT used during recognition - only the mathematical embeddings are compared. This is much faster (milliseconds vs seconds).

---

## 📊 Database Storage

### `students` table
```sql
id              | roll_number | first_name | photo_path
059337fa-...    | R22EI001    | John       | photos/students/R22EI001/profile.jpg
```

### `face_embeddings` table
```sql
id          | student_id  | embedding_vector (BLOB) | image_metadata (JSON)
abc123...   | 059337fa... | [encrypted 512D vector] | {"photo_path": "photos/students/R22EI001/photo_1.jpg"}
```

---

## 👁️ Viewing Photos in UI

### Student Management Window
- **Photo Column**: Shows profile.jpg as 50x50 thumbnail
- **Fallback**: If photo missing, shows 📸 ✅ (has embeddings) or 📸 ❌ (no embeddings)

```python
# Displays actual photo if exists
if student.photo_path and Path(student.photo_path).exists():
    Show profile.jpg as thumbnail
else:
    Show emoji indicator
```

---

## 🔒 Privacy & Security

### Why Two Storage Methods?

| Aspect | Profile Photos | Face Embeddings |
|--------|---------------|-----------------|
| **Purpose** | Human viewing | Machine comparison |
| **Format** | JPG images | Binary vectors |
| **Storage** | Disk (unencrypted) | Database (encrypted) |
| **Size** | ~50 KB each | 2 KB each |
| **Privacy** | Can identify person | Cannot reverse to photo |
| **GDPR** | Personal data | Pseudonymized data |

### Security Features

1. **Encrypted Embeddings**: AES-256-GCM encryption
2. **No Facial Features**: Embeddings cannot be reversed to original photo
3. **Access Control**: Only authenticated professors can view photos
4. **Consent Management**: Students must consent before photos are taken

---

## 🛠️ Photo Operations

### View All Photos for a Student
```powershell
ls photos/students/R22EI001/
```

### Check if Photo Exists
```python
from pathlib import Path
photo_path = "photos/students/R22EI001/profile.jpg"
exists = Path(photo_path).exists()
```

### Export Photos with Reports
Photos can be included in attendance reports (feature can be added):
- Export student list with profile photos
- Generate ID cards with photos
- Attach photos to email notifications

---

## 📝 Migration Guide

If you have an **existing database** without photo_path column:

```powershell
# Run migration script
python scripts/add_photo_path_migration.py
```

This adds the `photo_path` column to the `students` table automatically.

---

## 🎯 Usage Tips

### Best Practices

1. **Photo Quality**: Ensure good lighting when capturing photos
2. **Multiple Angles**: 5 photos capture different expressions/angles for better recognition
3. **Backup**: Regularly backup the `photos/` folder
4. **Cleanup**: Delete photos when student is deactivated (implement in delete_student)

### Storage Estimates

| Students | Photos per Student | Disk Space |
|----------|-------------------|------------|
| 100 | 5 | ~25 MB |
| 500 | 5 | ~125 MB |
| 1,000 | 5 | ~250 MB |
| 5,000 | 5 | ~1.25 GB |

### Optimization

- **Compress photos**: Use JPEG quality 85 instead of 100
- **Resize images**: Store at 640x480 instead of full resolution
- **Cloud storage**: Move old photos to S3/Azure for long-term storage

---

## 🔄 Complete Workflow

### 1. Add Student
```
Open Add Student Wizard → Enter details → Capture 5 photos
↓
Photos saved to: photos/students/ROLLNUMBER/
↓
Embeddings generated and stored in database
↓
Profile photo linked to student record
```

### 2. View Student
```
Open Student Management → Table shows thumbnails
↓
Click photo to view full resolution
↓
View all 5 training photos
```

### 3. Mark Attendance
```
Kiosk Mode → Camera detects face
↓
Generate live embedding
↓
Compare with database embeddings (NOT photos)
↓
Match found → Attendance marked
```

---

## 🆘 Troubleshooting

### Photos Not Showing in Table
```python
# Check if photo_path exists
student.photo_path  # Should be: photos/students/R22EI001/profile.jpg

# Check if file exists on disk
Path(student.photo_path).exists()  # Should be True
```

### Photos Taking Too Much Space
```powershell
# Check current usage
Get-ChildItem -Path photos -Recurse | Measure-Object -Property Length -Sum

# Compress old photos
python scripts/compress_photos.py
```

### Missing Photos After System Crash
- Photos are saved immediately during capture (before Save button)
- Check `photos/students/ROLLNUMBER/` folder
- Database embeddings are independent of photo files

---

## 📱 Future Enhancements

### Planned Features

1. **Photo Gallery**: View all student photos in grid layout
2. **Photo Editor**: Crop, rotate, adjust brightness before saving
3. **Bulk Import**: Upload photos from external source (Excel + photos folder)
4. **Export with Photos**: Include profile photos in Excel reports
5. **Cloud Sync**: Automatically backup photos to cloud storage
6. **Face Quality Score**: Show quality metrics for each captured photo
7. **Photo Comparison**: Side-by-side view of captured vs live kiosk photo

---

## 📚 Technical Details

### Photo Capture Code
```python
# gui/professor/add_student_wizard.py (line 786)
def capture_photo(self):
    if self.camera and self.camera.isOpened():
        ret, frame = self.camera.read()
        if ret:
            self.captured_photos.append(frame)  # Store in memory
```

### Photo Save Code
```python
# gui/professor/add_student_wizard.py (line 820)
for i, photo in enumerate(self.captured_photos):
    # Save to disk
    photo_filename = photos_dir / f'photo_{i+1}.jpg'
    cv2.imwrite(str(photo_filename), photo)
    
    # Generate embedding
    embedding_vector = generate_embedding(photo)
```

### Photo Display Code
```python
# gui/professor/student_management.py (line 370)
if student.photo_path and Path(student.photo_path).exists():
    pixmap = QPixmap(student.photo_path)
    photo_label.setPixmap(pixmap.scaled(50, 50))
```

---

## ✅ Summary

**Photos are stored in TWO places:**

1. **📁 Disk Files** (`photos/students/ROLLNUMBER/`)
   - Purpose: Display in UI, human viewing
   - Format: JPG images (50 KB each)
   - Count: 5 photos per student

2. **💾 Database** (`face_embeddings` table)
   - Purpose: Fast face recognition
   - Format: Encrypted 512D vectors (2 KB each)
   - Count: 5 embeddings per student

**This dual approach gives you:**
- ✅ Fast recognition (embeddings in database)
- ✅ Visual display (photos on disk)
- ✅ Privacy protection (encrypted embeddings)
- ✅ Human verification (view actual photos)

---

## 🎓 Login & Test

**Default Admin Credentials:**
- Email: `admin@attendance.system`
- Password: `Admin123`

**Test the photo storage:**
1. Login → Add Student → Enter details
2. Capture 5 photos with camera
3. Click Save
4. Open Student Management → See profile photo in table
5. Check folder: `photos/students/YOUR_ROLL_NUMBER/`

---

**Need help?** Check the logs in `logs/attendance_system.log` for detailed photo storage operations.
