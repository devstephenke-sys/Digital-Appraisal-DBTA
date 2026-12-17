'use client';

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { Appraisal } from '@/types';
import { DashboardLayout } from '@/components/layout/dashboard-layout';
import Link from 'next/link';
import { useAppStore } from '@/lib/store';

export default function EmployeeDashboard() {
  const user = useAppStore((state) => state.user);
  const [appraisals, setAppraisals] = useState<Appraisal[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) {
      window.location.href = '/login';
      return;
    }

    // Allow any user who is not director or supervisor (default to employee)
    const role = user.role?.toLowerCase() || '';
    if (role === 'director' || role === 'supervisor') {
      window.location.href = '/unauthorized';
      return;
    }

    loadAppraisals();
  }, [user]);

  const loadAppraisals = async () => {
    try {
      setIsLoading(true);
      const data = await api.getAppraisals();
      setAppraisals(data.results || data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load appraisals');
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'SELF_SUBMITTED':
        return 'bg-blue-100 text-blue-800';
      case 'PENDING_APPROVAL':
        return 'bg-yellow-100 text-yellow-800';
      case 'FINALIZED':
        return 'bg-green-100 text-green-800';
      case 'RETURNED':
        return 'bg-orange-100 text-orange-800';
      default:
        return 'bg-slate-100 text-slate-800';
    }
  };

  const getActionButton = (appraisal: Appraisal) => {
    if (appraisal.status === 'FINALIZED') {
      return <span className="text-slate-500">View Results</span>;
    }
    if (appraisal.status === 'RETURNED') {
      return <span className="text-orange-600 font-medium">Revise</span>;
    }
    if (appraisal.status === 'SELF_SUBMITTED') {
      return <span className="text-slate-500">Submitted</span>;
    }
    return <span className="text-blue-900 font-medium">Continue</span>;
  };

  if (isLoading) {
    return (
      <DashboardLayout title="Employee Dashboard">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-900"></div>
        </div>
      </DashboardLayout>
    );
  }

  if (error) {
    return (
      <DashboardLayout title="Employee Dashboard">
        <div className="bg-red-50 border border-red-200 rounded-md p-4">
          <p className="text-red-800">{error}</p>
        </div>
      </DashboardLayout>
    );
  }

  const completedCount = appraisals.filter((a) => a.status === 'FINALIZED').length;
  const inProgressCount = appraisals.filter((a) => a.status !== 'FINALIZED').length;

  return (
    <DashboardLayout title="Employee Dashboard">
      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
          <div className="flex items-center space-x-4">
            <div className="p-3 bg-green-100 rounded-full">
              <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <div>
              <h3 className="font-semibold text-slate-900">Completed</h3>
              <p className="text-2xl font-bold text-green-600">{completedCount}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
          <div className="flex items-center space-x-4">
            <div className="p-3 bg-yellow-100 rounded-full">
              <svg className="w-6 h-6 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <div>
              <h3 className="font-semibold text-slate-900">In Progress</h3>
              <p className="text-2xl font-bold text-yellow-600">{inProgressCount}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
          <div className="flex items-center space-x-4">
            <div className="p-3 bg-blue-100 rounded-full">
              <svg className="w-6 h-6 text-blue-900" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
            <div>
              <h3 className="font-semibold text-slate-900">Total</h3>
              <p className="text-2xl font-bold text-slate-900">{appraisals.length}</p>
            </div>
          </div>
        </div>
      </div>

      {/* My Appraisals */}
      <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
        <h2 className="text-lg font-semibold text-slate-900 mb-4">My Appraisals</h2>
        {appraisals.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200">
              <thead>
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Template
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Cycle
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Updated
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {appraisals.map((appraisal) => (
                  <tr key={appraisal.id}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-900">
                      {appraisal.template_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600">
                      {appraisal.cycle_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(appraisal.status)}`}>
                        {appraisal.status.replace(/_/g, ' ')}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600">
                      {appraisal.updated_at ? new Date(appraisal.updated_at).toLocaleDateString() : '-'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      {getActionButton(appraisal)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-8">
            <p className="text-slate-500 mb-4">No appraisals found</p>
            <p className="text-sm text-slate-400">Contact your supervisor to get started</p>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
