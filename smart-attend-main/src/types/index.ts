// Core types for the Smart Attendance System

export type UserRole = 'ADMIN' | 'PROFESSOR' | 'VIEWER';

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
}

export interface AuthTokens {
  access_token: string;
  refresh_token?: string;
}

export interface LoginResponse extends AuthTokens {
  user: User;
}

export interface Student {
  id: string;
  roll_number: string;
  name: string;
  email: string;
  department: string;
  year: number;
  photos?: string[];
  consent?: ConsentData;
  created_at: string;
  updated_at: string;
}

export interface ConsentData {
  date: string;
  version: string;
  ip_address?: string;
}

export interface Session {
  id: string;
  class_name: string;
  subject: string;
  start_time: string;
  end_time: string;
  auto_close: boolean;
  status: 'scheduled' | 'active' | 'completed' | 'cancelled';
  created_by: string;
  created_at: string;
}

export interface AttendanceRecord {
  id: string;
  session_id: string;
  student_id: string;
  student: Student;
  timestamp: string;
  confidence: number;
  device_id: string;
  status: 'present' | 'absent' | 'late';
}

export interface AttendanceMarkResponse {
  status: 'present' | 'absent' | 'late' | 'duplicate' | 'low_confidence';
  student?: Student;
  confidence: number;
  timestamp: string;
  message?: string;
}

export interface DashboardStats {
  total_students: number;
  today_sessions: number;
  attendance_rate: number;
  defaulters_count: number;
  recent_attendance: Array<{
    date: string;
    count: number;
  }>;
}

export interface Report {
  id: string;
  type: 'session_wise' | 'student_wise' | 'defaulters';
  filters: Record<string, any>;
  data: any[];
  generated_at: string;
}

export interface AuditLog {
  id: string;
  user_id: string;
  user_name: string;
  action: string;
  entity_type: string;
  entity_id: string;
  details: Record<string, any>;
  timestamp: string;
}
