"""
Reports API Routes
Generate attendance reports
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, date
import logging
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment

from database.connection import get_db
from database.models import Student, AttendanceRecord, AttendanceStatus, ClassSession, User
from api.routes.auth import get_current_user
from sqlalchemy import func

logger = logging.getLogger(__name__)

router = APIRouter()

class DashboardStats(BaseModel):
    total_students: int
    today_sessions: int
    attendance_rate: float
    defaulters_count: int

@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(current_user: User = Depends(get_current_user)):
    """Get dashboard statistics"""
    try:
        with get_db() as db:
            total_students = db.query(Student).filter(Student.is_active == True).count()
            
            today = datetime.utcnow().date()
            today_sessions = db.query(ClassSession).filter(
                func.date(ClassSession.start_time) == today
            ).count()
            
            # Calculate attendance rate (last 7 days)
            total_records = db.query(AttendanceRecord).count()
            present_records = db.query(AttendanceRecord).filter(
                AttendanceRecord.status == AttendanceStatus.PRESENT
            ).count()
            attendance_rate = (present_records / total_records * 100) if total_records > 0 else 0
            
            # Count defaulters (<75% attendance)
            defaulters = 0
            students = db.query(Student).filter(Student.is_active == True).all()
            for student in students:
                total = db.query(AttendanceRecord).filter(
                    AttendanceRecord.student_id == student.id
                ).count()
                present = db.query(AttendanceRecord).filter(
                    AttendanceRecord.student_id == student.id,
                    AttendanceRecord.status == AttendanceStatus.PRESENT
                ).count()
                if total > 0 and (present / total * 100) < 75:
                    defaulters += 1
            
            return DashboardStats(
                total_students=total_students,
                today_sessions=today_sessions,
                attendance_rate=round(attendance_rate, 2),
                defaulters_count=defaulters
            )
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")

@router.get("/student-wise")
async def get_student_wise_report(
    start_date: date = Query(...),
    end_date: date = Query(...),
    department: Optional[str] = None,
    year: Optional[int] = None,
    current_user: User = Depends(get_current_user)
):
    """Get student-wise attendance report"""
    try:
        with get_db() as db:
            query = db.query(Student).filter(Student.is_active == True)
            if department:
                query = query.filter(Student.department == department)
            if year:
                query = query.filter(Student.year == year)
            
            students = query.all()
            report_data = []
            
            for student in students:
                records = db.query(AttendanceRecord).join(ClassSession).filter(
                    AttendanceRecord.student_id == student.id,
                    ClassSession.start_time >= datetime.combine(start_date, datetime.min.time()),
                    ClassSession.start_time <= datetime.combine(end_date, datetime.max.time())
                ).all()
                
                total = len(records)
                present = sum(1 for r in records if r.status == AttendanceStatus.PRESENT)
                percentage = (present / total * 100) if total > 0 else 0
                
                report_data.append({
                    "id": student.id,
                    "roll_number": student.roll_number,
                    "name": f"{student.first_name} {student.last_name}",
                    "department": student.department,
                    "year": student.year,
                    "total_sessions": total,
                    "present": present,
                    "percentage": round(percentage, 2),
                    "photo_path": f"/photos/students/{student.roll_number}/profile.jpg" if student.photo_path else None
                })
            
            return {"data": report_data}
    except Exception as e:
        logger.error(f"Error generating report: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to generate report")

@router.post("/export/excel")
async def export_to_excel(
    report_type: str,
    start_date: date,
    end_date: date,
    current_user: User = Depends(get_current_user)
):
    """Export report to Excel"""
    try:
        wb = Workbook()
        ws = wb.active
        ws.title = "Attendance Report"
        
        # Header style
        header_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        
        # Add headers
        headers = ["Roll Number", "Name", "Department", "Year", "Total Sessions", "Present", "Attendance %"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")
        
        # Fetch data
        with get_db() as db:
            students = db.query(Student).filter(Student.is_active == True).all()
            
            for row_idx, student in enumerate(students, 2):
                records = db.query(AttendanceRecord).join(ClassSession).filter(
                    AttendanceRecord.student_id == student.id,
                    ClassSession.start_time >= datetime.combine(start_date, datetime.min.time()),
                    ClassSession.start_time <= datetime.combine(end_date, datetime.max.time())
                ).all()
                
                total = len(records)
                present = sum(1 for r in records if r.status == AttendanceStatus.PRESENT)
                percentage = (present / total * 100) if total > 0 else 0
                
                ws.cell(row=row_idx, column=1, value=student.roll_number)
                ws.cell(row=row_idx, column=2, value=f"{student.first_name} {student.last_name}")
                ws.cell(row=row_idx, column=3, value=student.department)
                ws.cell(row=row_idx, column=4, value=student.year)
                ws.cell(row=row_idx, column=5, value=total)
                ws.cell(row=row_idx, column=6, value=present)
                ws.cell(row=row_idx, column=7, value=f"{percentage:.1f}%")
                
                # Color code attendance %
                if percentage < 75:
                    ws.cell(row=row_idx, column=7).fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
                elif percentage >= 90:
                    ws.cell(row=row_idx, column=7).fill = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            ws.column_dimensions[column_letter].width = max_length + 2
        
        # Save to BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        
        return Response(
            content=output.getvalue(),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename=attendance_report_{start_date}_{end_date}.xlsx"}
        )
        
    except Exception as e:
        logger.error(f"Error exporting to Excel: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to export report")
