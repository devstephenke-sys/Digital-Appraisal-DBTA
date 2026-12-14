'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { SupervisorEvaluation, SupervisorEvaluationRating } from '@/types';
import { DashboardLayout } from '@/components/layout/dashboard-layout';
import { useAppStore } from '@/lib/store';

const ASSESSMENT_AREAS = [
  { key: 'LEADERSHIP_DIRECTION', label: 'Leadership & Direction', weight: 0.20 },
  { key: 'COMMUNICATION', label: 'Communication', weight: 0.20 },
  { key: 'COACHING_DEVELOPMENT', label: 'Coaching & Development', weight: 0.20 },
  { key: 'PERFORMANCE_MANAGEMENT', label: 'Performance Management', weight: 0.15 },
  { key: 'CULTURE_TEAMWORK', label: 'Culture & Teamwork', weight: 0.15 },
  { key: 'STRATEGIC_LEADERSHIP', label: 'Strategic Leadership', weight: 0.10 },
];

export default function SupervisorEvaluationsPage() {
  const router = useRouter();
  const user = useAppStore((state) => state.user);
  const [evaluations, setEvaluations] = useState<SupervisorEvaluation[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (user?.role !== 'director') {
      router.push('/unauthorized');
      return;
    }

    loadEvaluations();
  }, [user]);

  const loadEvaluations = async () => {
    try {
      setIsLoading(true);
      const data = await api.getSupervisorEvaluations();
      setEvaluations(data.results || data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load evaluations');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreateNew = async () => {
    try {
      const response = await api.createSupervisorEvaluation({
        status: 'DRAFT',
        is_anonymous: false,
      });
      router.push(`/director/supervisor-evaluations/${response.id}`);
    } catch (err: any) {
      alert('Failed to create evaluation: ' + (err.response?.data?.detail || 'Unknown error'));
    }
  };

  if (isLoading) {
    return (
      <DashboardLayout title="Supervisor Evaluations">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-900"></div>
        </div>
      </DashboardLayout>
    );
  }

  if (error) {
    return (
      <DashboardLayout title="Supervisor Evaluations">
        <div className="bg-red-50 border border-red-200 rounded-md p-4">
          <p className="text-red-800">{error}</p>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout title="Supervisor Evaluations (Section D)">
      <div className="mb-6 flex justify-between items-center">
        <p className="text-slate-600">
          Evaluate supervisor performance (separate from employee appraisals)
        </p>
        <button
          onClick={handleCreateNew}
          className="bg-blue-900 text-white px-4 py-2 rounded-md hover:bg-blue-800"
        >
          New Evaluation
        </button>
      </div>

      {evaluations.length > 0 ? (
        <div className="bg-white rounded-lg shadow-sm border border-slate-200">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200">
              <thead>
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Supervisor
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Cycle
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Submitted
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Anonymous
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {evaluations.map((evaluation) => (
                  <tr key={evaluation.id}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-900">
                      {evaluation.supervisor_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600">
                      {evaluation.cycle_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                        evaluation.status === 'SUBMITTED' ? 'bg-green-100 text-green-800' :
                        evaluation.status === 'DRAFT' ? 'bg-yellow-100 text-yellow-800' :
                        'bg-slate-100 text-slate-800'
                      }`}>
                        {evaluation.status.replace(/_/g, ' ')}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600">
                      {evaluation.submitted_at ? new Date(evaluation.submitted_at).toLocaleDateString() : '-'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600">
                      {evaluation.is_anonymous ? 'Yes' : 'No'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      <button
                        onClick={() => router.push(`/director/supervisor-evaluations/${evaluation.id}`)}
                        className="text-blue-900 hover:text-blue-700 font-medium"
                      >
                        {evaluation.status === 'SUBMITTED' ? 'View' : 'Edit'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-8 text-center">
          <p className="text-slate-500 mb-4">No supervisor evaluations found</p>
          <button
            onClick={handleCreateNew}
            className="bg-blue-900 text-white px-4 py-2 rounded-md hover:bg-blue-800"
          >
            Create First Evaluation
          </button>
        </div>
      )}
    </DashboardLayout>
  );
}
