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
  employee: number;
  employee_name: string;
  supervisor: number;
  supervisor_name: string;
  cycle: number;
  cycle_name: string;
  template_version: number;
  template_name: string;
  status: string;
  status_history: any[];
  self_submitted_at?: string;
  supervisor_submitted_at?: string;
  approved_at?: string;
  finalized_at?: string;
  reopened_at?: string;
  created_at: string;
  updated_at: string;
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
  total_employees: number;
  self_assessments_submitted: number;
  supervisor_assessments_in_progress: number;
  pending_approval: number;
  finalized: number;
  overdue: number;
  returned: number;
}

export interface SupervisorWorkload {
  supervisor_id: number;
  supervisor_name: string;
  total_assigned: number;
  completed: number;
  in_progress: number;
  pending: number;
  overdue: number;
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

// Section D: Supervisor Evaluation Types
export interface SupervisorEvaluation {
  id: number;
  evaluator: number;
  evaluator_name: string;
  supervisor: number;
  supervisor_name: string;
  cycle: number;
  cycle_name: string;
  status: string;
  submitted_at?: string;
  is_anonymous: boolean;
  created_at: string;
  updated_at: string;
  ratings: SupervisorEvaluationRating[];
}

export interface SupervisorEvaluationRating {
  id: number;
  evaluation: number;
  assessment_area: string;
  weight: number;
  rating?: number;
  weighted_score?: number;
  comment: string;
  created_at: string;
}
