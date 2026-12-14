import { authUtils } from './auth';
import { useRouter } from 'next/navigation';
import { useEffect } from 'react';

export function useRequireAuth(requiredRole?: 'director' | 'supervisor' | 'employee') {
  const router = useRouter();

  useEffect(() => {
    if (!authUtils.isAuthenticated()) {
      router.push('/login');
      return;
    }

    if (requiredRole && !authUtils.hasRole(requiredRole)) {
      router.push('/unauthorized');
      return;
    }
  }, [router, requiredRole]);

  return {
    user: authUtils.getUser(),
    isAuthenticated: authUtils.isAuthenticated(),
    hasRole: authUtils.hasRole.bind(authUtils),
  };
}

export function withAuth<P extends object>(
  Component: React.ComponentType<P>,
  requiredRole?: 'director' | 'supervisor' | 'employee'
) {
  return function AuthenticatedComponent(props: P) {
    const { isAuthenticated, user } = useRequireAuth(requiredRole);

    if (!isAuthenticated) {
      return null; // Will redirect in the hook
    }

    return <Component {...props} user={user} />;
  };
}
