'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAppStore } from '@/lib/store';
import { authUtils } from '@/lib/auth';

export default function Home() {
  const router = useRouter();
  const user = useAppStore((state) => state.user);
  const setUser = useAppStore((state) => state.setUser);

  useEffect(() => {
    // Initialize auth from localStorage
    if (!user) {
      const storedUser = authUtils.getUser();
      if (storedUser) {
        setUser(storedUser);
      } else {
        router.push('/login');
        return;
      }
    }

    // Redirect based on user role
    if (user) {
      if (user.role === 'director') {
        router.push('/director/dashboard');
      } else if (user.role === 'supervisor') {
        router.push('/supervisor/dashboard');
      } else {
        router.push('/employee/dashboard');
      }
    }
  }, [user, router, setUser]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50">
      <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-900"></div>
    </div>
  );
}
