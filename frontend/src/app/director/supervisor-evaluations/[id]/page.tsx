'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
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

export default function SupervisorEvaluationDetail() {
  const params = useParams();
  const router = useRouter();
  const user = useAppStore((state) => state.user);
  const [evaluation, setEvaluation] = useState<SupervisorEvaluation | null>(null);
  const [ratings, setRatings] = useState<Record<string, { rating: number; comment: string }>>({});
  const [isAnonymous, setIsAnonymous] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (user?.role !== 'director') {
      router.push('/unauthorized');
      return;
    }

    loadEvaluation();
  }, [params.id, user]);

  const loadEvaluation = async () => {
    try {
      setIsLoading(true);
      const data = await api.getSupervisorEvaluation(Number(params.id));
      setEvaluation(data);
      setIsAnonymous(data.is_anonymous);

      const ratingsMap: Record<string, { rating: number; comment: string }> = {};
      data.ratings.forEach((r: SupervisorEvaluationRating) => {
        ratingsMap[r.assessment_area] = { rating: r.rating || 0, comment: r.comment || '' };
      });
      setRatings(ratingsMap);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load evaluation');
    } finally {
      setIsLoading(false);
    }
  };

  const handleRatingChange = (area: string, value: number) => {
    setRatings((prev) => ({
      ...prev,
      [area]: { ...prev[area], rating: value, comment: prev[area]?.comment || '' }
    }));
  };

  const handleCommentChange = (area: string, value: string) => {
    setRatings((prev) => ({
      ...prev,
      [area]: { ...prev[area], rating: prev[area]?.rating || 0, comment: value }
    }));
  };

  const handleSave = async () => {
    try {
      setIsSaving(true);
      const ratingUpdates = ASSESSMENT_AREAS.map((area) => ({
        assessment_area: area.key,
        weight: area.weight,
        rating: ratings[area.key]?.rating || 0,
        comment: ratings[area.key]?.comment || '',
      }));

      await api.updateSupervisorEvaluation(Number(params.id), {
        ratings: ratingUpdates,
        is_anonymous,
      });
      alert('Evaluation saved successfully');
    } catch (err: any) {
      alert('Failed to save: ' + (err.response?.data?.detail || 'Unknown error'));
    } finally {
      setIsSaving(false);
    }
  };

  const handleSubmit = async () => {
    if (!confirm('Are you sure you want to submit this evaluation? You cannot edit after submission.')) {
      return;
    }

    try {
      setIsSaving(true);
      await handleSave();
      await api.submitSupervisorEvaluation(Number(params.id));
      alert('Evaluation submitted successfully');
      router.push('/director/supervisor-evaluations');
    } catch (err: any) {
      alert('Failed to submit: ' + (err.response?.data?.detail || 'Unknown error'));
    } finally {
      setIsSaving(false);
    }
  };

  const calculateTotalScore = () => {
    let total = 0;
    ASSESSMENT_AREAS.forEach((area) => {
      const rating = ratings[area.key]?.rating || 0;
      total += rating * area.weight;
    });
    return total.toFixed(2);
  };

  if (isLoading) {
    return (
      <DashboardLayout title="Supervisor Evaluation">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-900"></div>
        </div>
      </DashboardLayout>
    );
  }

  if (error) {
    return (
      <DashboardLayout title="Supervisor Evaluation">
        <div className="bg-red-50 border border-red-200 rounded-md p-4">
          <p className="text-red-800">{error}</p>
        </div>
      </DashboardLayout>
    );
  }

  const canEdit = evaluation?.status !== 'SUBMITTED';

  return (
    <DashboardLayout title="Supervisor Evaluation (Section D)">
      <div className="mb-6">
        <button
          onClick={() => router.back()}
          className="text-slate-600 hover:text-slate-900 mb-4 inline-flex items-center"
        >
          ← Back
        </button>
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-xl font-semibold text-slate-900">
              {evaluation?.supervisor_name || 'New Evaluation'}
            </h2>
            <p className="text-slate-600">{evaluation?.cycle_name || 'Select a cycle'}</p>
          </div>
          <div className="flex items-center space-x-4">
            <label className="flex items-center space-x-2">
              <input
                type="checkbox"
                checked={isAnonymous}
                onChange={(e) => setIsAnonymous(e.target.checked)}
                disabled={!canEdit}
                className="rounded"
              />
              <span className="text-sm text-slate-600">Anonymous</span>
            </label>
            <span className={`px-3 py-1 text-sm font-medium rounded-full ${
              evaluation?.status === 'SUBMITTED' ? 'bg-green-100 text-green-800' :
              evaluation?.status === 'DRAFT' ? 'bg-yellow-100 text-yellow-800' :
              'bg-slate-100 text-slate-800'
            }`}>
              {evaluation?.status.replace(/_/g, ' ')}
            </span>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6 mb-6">
        <h3 className="text-lg font-semibold text-slate-900 mb-4">Assessment Areas</h3>

        <div className="space-y-6">
          {ASSESSMENT_AREAS.map((area) => (
            <div key={area.key} className="border-b border-slate-100 pb-6 last:border-0 last:pb-0">
              <div className="flex justify-between items-start mb-2">
                <div>
                  <p className="text-sm font-medium text-slate-900">{area.label}</p>
                  <p className="text-xs text-slate-500">Weight: {(area.weight * 100).toFixed(0)}%</p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm text-slate-600 mb-1">
                    Rating (1-5)
                  </label>
                  <input
                    type="number"
                    min="1"
                    max="5"
                    step="0.5"
                    value={ratings[area.key]?.rating || 0}
                    onChange={(e) => handleRatingChange(area.key, Number(e.target.value))}
                    disabled={!canEdit}
                    className="w-full px-3 py-2 border border-slate-300 rounded-md focus:ring-2 focus:ring-blue-900 focus:border-blue-900 disabled:bg-slate-100"
                  />
                </div>
                <div>
                  <label className="block text-sm text-slate-600 mb-1">Comment (optional)</label>
                  <textarea
                    value={ratings[area.key]?.comment || ''}
                    onChange={(e) => handleCommentChange(area.key, e.target.value)}
                    disabled={!canEdit}
                    rows={2}
                    className="w-full px-3 py-2 border border-slate-300 rounded-md focus:ring-2 focus:ring-blue-900 focus:border-blue-900 disabled:bg-slate-100"
                  />
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="mt-6 pt-6 border-t border-slate-200">
          <div className="flex justify-between items-center">
            <p className="text-sm text-slate-600">Total Weighted Score</p>
            <p className="text-2xl font-bold text-slate-900">{calculateTotalScore()}/5.00</p>
          </div>
        </div>
      </div>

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
            {isSaving ? 'Submitting...' : 'Submit Evaluation'}
          </button>
        </div>
      )}
    </DashboardLayout>
  );
}
