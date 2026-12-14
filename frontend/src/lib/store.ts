import { create } from 'zustand';
import { User, Appraisal, DashboardStats } from '@/types';
import { authUtils } from './auth';

interface AppState {
  user: User | null;
  isLoading: boolean;
  error: string | null;
  currentAppraisal: Appraisal | null;
  dashboardStats: DashboardStats | null;

  setUser: (user: User | null) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setCurrentAppraisal: (appraisal: Appraisal | null) => void;
  setDashboardStats: (stats: DashboardStats | null) => void;
  initializeAuth: () => void;
  logout: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  user: null,
  isLoading: false,
  error: null,
  currentAppraisal: null,
  dashboardStats: null,

  setUser: (user) => set({ user }),
  setLoading: (isLoading) => set({ isLoading }),
  setError: (error) => set({ error }),
  setCurrentAppraisal: (currentAppraisal) => set({ currentAppraisal }),
  setDashboardStats: (dashboardStats) => set({ dashboardStats }),

  initializeAuth: () => {
    const user = authUtils.getUser();
    set({ user });
  },

  logout: () => {
    authUtils.clearAuth();
    set({ user: null, currentAppraisal: null, dashboardStats: null, error: null });
  },
}));
