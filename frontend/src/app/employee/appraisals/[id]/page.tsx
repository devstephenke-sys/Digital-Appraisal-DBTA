'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { DashboardLayout } from '@/components/layout/dashboard-layout';
import { useAppStore } from '@/lib/store';

export default function EmployeeAppraisalDetail() {
  const params = useParams();
  const router = useRouter();
  const user = useAppStore((state) => state.user);
  const [appraisal, setAppraisal] = useState<any>(null);
  const [ratings, setRatings] = useState<Record<number, { rating: number; comment: string }>>({});
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) {
      router.push('/login');
      return;
    }

    // Allow any user who is not director or supervisor (default to employee)
    const role = user.role?.toLowerCase() || '';
    if (role === 'director' || role === 'supervisor') {
      router.push('/unauthorized');
      return;
    }

    loadAppraisal();
  }, [params.id, user]);

  const loadAppraisal = async () => {
    try {
      setIsLoading(true);
      const data = await api.getAppraisal(Number(params.id));
      setAppraisal(data);

      // Load existing ratings
      const ratingsData = await api.getRatings(Number(params.id));
      const ratingsMap: Record<number, { rating: number; comment: string }> = {};
      ratingsData.forEach((r: any) => {
        ratingsMap[r.indicator] = { rating: r.rating, comment: r.comment || '' };
      });
      setRatings(ratingsMap);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load appraisal');
    } finally {
      setIsLoading(false);
    }
  };

  const handleRatingChange = (indicatorId: number, value: number) => {
    setRatings((prev) => ({
      ...prev,
      [indicatorId]: { ...prev[indicatorId], rating: value, comment: prev[indicatorId]?.comment || '' }
    }));
  };

  const handleCommentChange = (indicatorId: number, value: string) => {
    setRatings((prev) => ({
      ...prev,
      [indicatorId]: { ...prev[indicatorId], rating: prev[indicatorId]?.rating || 0, comment: value }
    }));
  };

  const handleSave = async () => {
    try {
      setIsSaving(true);
      const ratingUpdates = Object.entries(ratings).map(([indicatorId, data]) => ({
        indicator: Number(indicatorId),
        rating: data.rating,
        comment: data.comment
      }));

      await api.bulkUpdateRatings(Number(params.id), { ratings: ratingUpdates });
      alert('Draft saved successfully');
    } catch (err: any) {
      alert('Failed to save: ' + (err.response?.data?.detail || 'Unknown error'));
    } finally {
      setIsSaving(false);
    }
  };

  const handleSubmit = async () => {
    if (!confirm('Are you sure you want to submit your self-assessment? You cannot edit after submission.')) {
      return;
    }

    try {
      setIsSaving(true);
      await handleSave();
      await api.submitAppraisal(Number(params.id));
      alert('Self-assessment submitted successfully');
      router.push('/employee/dashboard');
    } catch (err: any) {
      alert('Failed to submit: ' + (err.response?.data?.detail || 'Unknown error'));
    } finally {
      setIsSaving(false);
    }
  };

  if (isLoading) {
    return (
      <DashboardLayout title="Self-Assessment">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-900"></div>
        </div>
      </DashboardLayout>
    );
  }

  if (error) {
    return (
      <DashboardLayout title="Self-Assessment">
        <div className="bg-red-50 border border-red-200 rounded-md p-4">
          <p className="text-red-800">{error}</p>
        </div>
      </DashboardLayout>
    );
  }

  if (!appraisal?.template_version?.sections) {
    return (
      <DashboardLayout title="Self-Assessment">
        <p className="text-slate-500">No template found for this appraisal</p>
      </DashboardLayout>
    );
  }

  const canEdit = !['SELF_SUBMITTED', 'PENDING_APPROVAL', 'FINALIZED'].includes(appraisal.status);

  return (
    <DashboardLayout title="Self-Assessment">
      <div className="mb-6">
        <button
          onClick={() => router.back()}
          className="text-slate-600 hover:text-slate-900 mb-4 inline-flex items-center"
        >
          ← Back
        </button>
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-xl font-semibold text-slate-900">{appraisal.template_name}</h2>
            <p className="text-slate-600">{appraisal.cycle_name}</p>
          </div>
          <span className={`px-3 py-1 text-sm font-medium rounded-full ${
            appraisal.status === 'FINALIZED' ? 'bg-green-100 text-green-800' :
            appraisal.status === 'SELF_SUBMITTED' ? 'bg-blue-100 text-blue-800' :
            'bg-slate-100 text-slate-800'
          }`}>
            {appraisal.status.replace(/_/g, ' ')}
          </span>
        </div>
      </div>

      {appraisal.template_version.sections.map((section: any) => (
        <div key={section.id} className="bg-white rounded-lg shadow-sm border border-slate-200 p-6 mb-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-2">
            {section.section_name} ({section.weight}%)
          </h3>
          <p className="text-slate-600 mb-4">{section.description}</p>

          <div className="space-y-4">
            {section.indicators.map((indicator: any) => (
              <div key={indicator.id} className="border-b border-slate-100 pb-4 last:border-0">
                <p className="text-sm font-medium text-slate-900 mb-2">{indicator.indicator_text}</p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm text-slate-600 mb-1">
                      Rating (0-{indicator.section?.rating_max || 5})
                    </label>
                    <input
                      type="number"
                      min="0"
                      max={indicator.section?.rating_max || 5}
                      value={ratings[indicator.id]?.rating || 0}
                      onChange={(e) => handleRatingChange(indicator.id, Number(e.target.value))}
                      disabled={!canEdit}
                      className="w-full px-3 py-2 border border-slate-300 rounded-md focus:ring-2 focus:ring-blue-900 focus:border-blue-900 disabled:bg-slate-100"
                    />
                  </div>
                  <div>
                    <label className="block text-sm text-slate-600 mb-1">Comment (optional)</label>
                    <textarea
                      value={ratings[indicator.id]?.comment || ''}
                      onChange={(e) => handleCommentChange(indicator.id, e.target.value)}
                      disabled={!canEdit}
                      rows={2}
                      className="w-full px-3 py-2 border border-slate-300 rounded-md focus:ring-2 focus:ring-blue-900 focus:border-blue-900 disabled:bg-slate-100"
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}

      {canEdit && (
        <div className="flex justify-end space-x-4">
          <button
            onClick={handleSave}
            disabled={isSaving}
            className="px-4 py-2 border border-slate-300 rounded-md text-slate-700 hover:bg-slate-50 disabled:opacity-50"
          >
            {isSaving ? 'Saving...' : 'Save Draft'}
          </button>
          <button
            onClick={handleSubmit}
            disabled={isSaving}
            className="px-4 py-2 bg-blue-900 text-white rounded-md hover:bg-blue-800 disabled:opacity-50"
          >
            {isSaving ? 'Submitting...' : 'Submit Assessment'}
          </button>
        </div>
      )}
    </DashboardLayout>
  );
}
