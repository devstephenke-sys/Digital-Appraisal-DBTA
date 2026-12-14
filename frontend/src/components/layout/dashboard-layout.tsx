'use client';

import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useAppStore } from '@/lib/store';
import { api } from '@/lib/api';
import { authUtils } from '@/lib/auth';

interface DashboardLayoutProps {
  children: React.ReactNode;
  title: string;
}

export function DashboardLayout({ children, title }: DashboardLayoutProps) {
  const router = useRouter();
  const user = useAppStore((state) => state.user);
  const setUser = useAppStore((state) => state.setUser);
  const logout = useAppStore((state) => state.logout);
  const [currentYear, setCurrentYear] = useState(2026);

  useEffect(() => {
    setCurrentYear(new Date().getFullYear());
  }, []);

  useEffect(() => {
    // Initialize auth from localStorage
    if (!user) {
      const storedUser = authUtils.getUser();
      if (storedUser) {
        setUser(storedUser);
      } else {
        router.push('/login');
      }
    }
  }, [user, router, setUser]);

  const handleLogout = async () => {
    try {
      await api.logout();
    } catch (err) {
      console.error('Logout error:', err);
    } finally {
      logout();
      router.push('/login');
    }
  };

  if (!user) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-900"></div>
      </div>
    );
  }

  const userRole = user.role;

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="bg-blue-900 text-white shadow-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-4">
              <Link href="/" className="flex items-center space-x-2">
                <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <span className="font-bold text-lg">DBTA Appraisal</span>
              </Link>
            </div>

            <nav className="flex items-center space-x-4">
              {userRole === 'director' && (
                <Link href="/director/dashboard" className="hover:text-blue-200 transition-colors">
                  Dashboard
                </Link>
              )}
              {userRole === 'supervisor' && (
                <Link href="/supervisor/dashboard" className="hover:text-blue-200 transition-colors">
                  Dashboard
                </Link>
              )}
              {userRole === 'employee' && (
                <Link href="/employee/dashboard" className="hover:text-blue-200 transition-colors">
                  Dashboard
                </Link>
              )}

              <div className="flex items-center space-x-3 ml-4 pl-4 border-l border-blue-700">
                <span className="text-sm">{user.first_name} {user.last_name}</span>
                <button
                  onClick={handleLogout}
                  className="text-sm bg-blue-800 hover:bg-blue-700 px-3 py-1 rounded transition-colors"
                >
                  Sign Out
                </button>
              </div>
            </nav>
          </div>
        </div>
      </header>

      {/* Page Header */}
      <div className="bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <h1 className="text-2xl font-bold text-slate-900">{title}</h1>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 mt-auto">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <p className="text-center text-sm text-slate-500">
            &copy; {currentYear} Don Bosco Tech Africa. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
  );
}
