// User Types
export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: 'director' | 'supervisor' | 'employee';
  department: Department;
  job_role: JobRole;
  is_active: boolean;
}

export interface Department {
  id: number;
  name: string;
  code: string;
}

export interface JobRole {
  id: number;
  title: string;
  department: number;
}

// Appraisal Types
export interface Appraisal {
  id: number;
  employee: User;
  supervisor: User;
  template: AppraisalTemplate;
  status: 'draft' | 'submitted' | 'supervisor_review' | 'director_review' | 'completed' | 'returned';
  period_start: string;
  period_end: string;
  created_at: string;
  updated_at: string;
  employee_score?: number;
  supervisor_score?: number;
  final_score?: number;
}

export interface AppraisalTemplate {
  id: number;
  name: string;
  job_role: number;
  version: string;
  is_active: boolean;
  sections: Section[];
}

export interface Section {
  id: number;
  template: number;
  name: string;
  description: string;
  weight: number;
  order: number;
  indicators: PerformanceIndicator[];
}

export interface PerformanceIndicator {
  id: number;
  section: number;
  criterion: string;
  description: string;
  weight: number;
  max_score: number;
  order: number;
}

export interface Rating {
  id: number;
  appraisal: number;
  indicator: number;
  employee_score: number;
  supervisor_score?: number;
  final_score?: number;
  employee_comment?: string;
  supervisor_comment?: string;
}

export interface AppraisalResult {
  id: number;
  appraisal: number;
  total_score: number;
  weighted_score: number;
  grade: string;
  section_scores: Record<number, number>;
}

export interface Comment {
  id: number;
  appraisal: number;
  author: User;
  role: string;
  content: string;
  created_at: string;
}

// Dashboard Types
export interface DashboardStats {
  total_appraisals: number;
  completed_appraisals: number;
  pending_appraisals: number;
  average_score: number;
  department_breakdown: Record<string, number>;
  grade_distribution: Record<string, number>;
}

export interface SupervisorWorkload {
  supervisor: User;
  pending_reviews: number;
  completed_reviews: number;
  total_employees: number;
}

// API Response Types
export interface ApiResponse<T> {
  data: T;
  message?: string;
}

export interface ApiError {
  error: string;
  detail?: string;
}

// Form Types
export interface LoginForm {
  username: string;
  password: string;
}

export interface SelfAssessmentForm {
  ratings: Record<number, {
    employee_score: number;
    employee_comment?: string;
  }>;
  overall_comment?: string;
}

export interface SupervisorReviewForm {
  ratings: Record<number, {
    supervisor_score: number;
    supervisor_comment?: string;
  }>;
  overall_comment?: string;
}
