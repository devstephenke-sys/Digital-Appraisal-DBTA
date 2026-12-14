import { User } from '@/types';

const AUTH_TOKEN_KEY = 'auth_token';
const USER_KEY = 'user';

export const authUtils = {
  setToken(token: string) {
    if (typeof window !== 'undefined') {
      localStorage.setItem(AUTH_TOKEN_KEY, token);
    }
  },

  getToken(): string | null {
    if (typeof window !== 'undefined') {
      return localStorage.getItem(AUTH_TOKEN_KEY);
    }
    return null;
  },

  setUser(user: User) {
    if (typeof window !== 'undefined') {
      localStorage.setItem(USER_KEY, JSON.stringify(user));
    }
  },

  getUser(): User | null {
    if (typeof window !== 'undefined') {
      const userStr = localStorage.getItem(USER_KEY);
      if (userStr) {
        try {
          return JSON.parse(userStr);
        } catch {
          return null;
        }
      }
    }
    return null;
  },

  clearAuth() {
    if (typeof window !== 'undefined') {
      localStorage.removeItem(AUTH_TOKEN_KEY);
      localStorage.removeItem(USER_KEY);
    }
  },

  isAuthenticated(): boolean {
    return this.getToken() !== null && this.getUser() !== null;
  },

  hasRole(role: string): boolean {
    const user = this.getUser();
    return user?.role === role;
  },

  isDirector(): boolean {
    return this.hasRole('director');
  },

  isSupervisor(): boolean {
    return this.hasRole('supervisor');
  },

  isEmployee(): boolean {
    return this.hasRole('employee');
  },
};
