import axios, { AxiosError, AxiosInstance } from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

// Helper function to get CSRF token from cookies
const getCSRFToken = (): string | null => {
  if (typeof document === 'undefined') return null;
  
  const cookies = document.cookie.split(';');
  for (const cookie of cookies) {
    const [name, value] = cookie.trim().split('=');
    if (name === 'csrftoken') {
      return decodeURIComponent(value);
    }
  }
  return null;
};

// Fetch CSRF token from Django
const fetchCSRFToken = async (): Promise<void> => {
  if (typeof document === 'undefined') return;
  
  try {
    await axios.get('http://localhost:8000/api/', {
      withCredentials: true,
    });
  } catch (error) {
    console.error('Failed to fetch CSRF token:', error);
  }
};

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      headers: {
        'Content-Type': 'application/json',
      },
      withCredentials: true, // Important for session-based auth
      timeout: 30000,
    });

    // Request interceptor to add CSRF token
    this.client.interceptors.request.use(async (config) => {
      // For POST, PUT, DELETE, PATCH requests, ensure we have CSRF token
      if (['post', 'put', 'delete', 'patch'].includes(config.method?.toLowerCase() || '')) {
        let csrfToken = getCSRFToken();
        
        // If no CSRF token, fetch it first
        if (!csrfToken) {
          await fetchCSRFToken();
          csrfToken = getCSRFToken();
        }
        
        if (csrfToken) {
          config.headers['X-CSRFToken'] = csrfToken;
        }
      }
      return config;
    });

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          // Handle unauthorized - redirect to login
          if (typeof window !== 'undefined') {
            window.location.href = '/login';
          }
        }
        return Promise.reject(error);
      }
    );
  }

  // Auth endpoints - Django REST Framework session auth
  async login(username: string, password: string) {
    const response = await this.client.post('/users/login/', {
      username,
      password,
    });
    return response.data;
  }

  async logout() {
    await this.client.post('/users/logout/');
  }

  async getCurrentUser() {
    const response = await this.client.get('/users/profiles/me/');
    const profile = response.data;
    // Transform backend response to frontend User type
    // Backend returns job_role_name as a string, or job_role as an object
    const jobRoleName = profile.job_role_name || profile.job_role?.name || 'employee';
    
    // Map job role names to simple role names
    let role = 'employee';
    if (jobRoleName.toLowerCase().includes('director')) {
      role = 'director';
    } else if (jobRoleName.toLowerCase().includes('supervisor')) {
      role = 'supervisor';
    }
    
    return {
      id: profile.user.id,
      username: profile.user.username,
      email: profile.user.email,
      first_name: profile.user.first_name,
      last_name: profile.user.last_name,
      role: role,
      department: profile.department,
      job_role: profile.job_role,
      is_active: profile.user.is_active,
    };
  }

  // User management
  async getUsers() {
    const response = await this.client.get('/users/');
    return response.data;
  }

  async getUser(id: number) {
    const response = await this.client.get(`/users/${id}/`);
    return response.data;
  }

  async getProfiles() {
    const response = await this.client.get('/users/profiles/');
    return response.data;
  }

  async getProfile(id: number) {
    const response = await this.client.get(`/users/profiles/${id}/`);
    return response.data;
  }

  async createProfile(data: any) {
    const response = await this.client.post('/users/profiles/', data);
    return response.data;
  }

  async updateProfile(id: number, data: any) {
    const response = await this.client.put(`/users/profiles/${id}/`, data);
    return response.data;
  }

  async deleteProfile(id: number) {
    const response = await this.client.delete(`/users/profiles/${id}/`);
    return response.data;
  }

  async getDepartments() {
    const response = await this.client.get('/users/departments/');
    return response.data;
  }

  async createDepartment(data: any) {
    const response = await this.client.post('/users/departments/', data);
    return response.data;
  }

  async updateDepartment(id: number, data: any) {
    const response = await this.client.put(`/users/departments/${id}/`, data);
    return response.data;
  }

  async deleteDepartment(id: number) {
    const response = await this.client.delete(`/users/departments/${id}/`);
    return response.data;
  }

  async getJobRoles() {
    const response = await this.client.get('/users/job-roles/');
    return response.data;
  }

  async createJobRole(data: any) {
    const response = await this.client.post('/users/job-roles/', data);
    return response.data;
  }

  async updateJobRole(id: number, data: any) {
    const response = await this.client.put(`/users/job-roles/${id}/`, data);
    return response.data;
  }

  async deleteJobRole(id: number) {
    const response = await this.client.delete(`/users/job-roles/${id}/`);
    return response.data;
  }

  // Appraisal templates
  async getTemplates() {
    const response = await this.client.get('/templates/');
    return response.data;
  }

  async getTemplate(id: number) {
    const response = await this.client.get(`/templates/${id}/`);
    return response.data;
  }

  // Appraisals
  async getAppraisals(params?: Record<string, any>) {
    const response = await this.client.get('/appraisals/', { params });
    return response.data;
  }

  async getAppraisal(id: number) {
    const response = await this.client.get(`/appraisals/${id}/`);
    return response.data;
  }

  async createAppraisal(data: any) {
    const response = await this.client.post('/appraisals/', data);
    return response.data;
  }

  async updateAppraisal(id: number, data: any) {
    const response = await this.client.put(`/appraisals/${id}/`, data);
    return response.data;
  }

  async submitAppraisal(id: number) {
    const response = await this.client.post(`/appraisals/${id}/submit_self_assessment/`);
    return response.data;
  }

  async submitSupervisorAssessment(id: number) {
    const response = await this.client.post(`/appraisals/${id}/submit_supervisor_assessment/`);
    return response.data;
  }

  async returnAppraisal(id: number, reason: string) {
    const response = await this.client.post(`/appraisals/${id}/return_for_revision/`, { reason });
    return response.data;
  }

  async finalizeAppraisal(id: number) {
    const response = await this.client.post(`/appraisals/${id}/finalize/`);
    return response.data;
  }

  // Ratings
  async getRatings(appraisalId: number) {
    const response = await this.client.get(`/appraisals/${appraisalId}/ratings/`);
    return response.data;
  }

  async updateRating(ratingId: number, data: any) {
    const response = await this.client.put(`/appraisals/ratings/${ratingId}/`, data);
    return response.data;
  }

  async bulkUpdateRatings(appraisalId: number, data: any) {
    const response = await this.client.put(`/appraisals/${appraisalId}/ratings/bulk/`, data);
    return response.data;
  }

  // Comments
  async getComments(appraisalId: number) {
    const response = await this.client.get(`/appraisals/${appraisalId}/comments/`);
    return response.data;
  }

  async addComment(appraisalId: number, content: string) {
    const response = await this.client.post(`/appraisals/${appraisalId}/comments/`, { content });
    return response.data;
  }

  // Dashboard
  async getDashboardStats() {
    const response = await this.client.get('/appraisals/dashboard_stats/');
    return response.data;
  }

  async getSupervisorWorkload() {
    const response = await this.client.get('/appraisals/supervisor_workload/');
    return response.data;
  }

  // Results
  async getAppraisalResult(appraisalId: number) {
    const response = await this.client.get(`/appraisals/${appraisalId}/result/`);
    return response.data;
  }

  // Section D: Supervisor Evaluations
  async getSupervisorEvaluations(params?: Record<string, any>) {
    const response = await this.client.get('/appraisals/supervisor-evaluations/', { params });
    return response.data;
  }

  async getSupervisorEvaluation(id: number) {
    const response = await this.client.get(`/appraisals/supervisor-evaluations/${id}/`);
    return response.data;
  }

  async createSupervisorEvaluation(data: any) {
    const response = await this.client.post('/appraisals/supervisor-evaluations/', data);
    return response.data;
  }

  async updateSupervisorEvaluation(id: number, data: any) {
    const response = await this.client.put(`/appraisals/supervisor-evaluations/${id}/`, data);
    return response.data;
  }

  async submitSupervisorEvaluation(id: number) {
    const response = await this.client.post(`/appraisals/supervisor-evaluations/${id}/submit/`);
    return response.data;
  }
}

export const api = new ApiClient();
