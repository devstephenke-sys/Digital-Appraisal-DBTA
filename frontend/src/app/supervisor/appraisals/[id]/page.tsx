'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { api } from '@/lib/api';
import { Appraisal, Section, Rating, AppraisalTemplate } from '@/types';
import { DashboardLayout } from '@/components/layout/dashboard-layout';
import { useAppStore } from '@/lib/store';

export default function SupervisorReviewPage() {
  const params = useParams();
  const router = useRouter();
  const user = useAppStore((state) => state.user);
  const [appraisal, setAppraisal] = useState<Appraisal | null>(null);
  const [template, setTemplate] = useState<AppraisalTemplate | null>(null);
  const [ratings, setRatings] = useState<Record<number, any>>({});
  const [overallComment, setOverallComment] = useState('');
  const [returnComment, setReturnComment] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);
  const [showReturnDialog, setShowReturnDialog] = useState(false);

  useEffect(() => {
    if (user?.role !== 'supervisor') {
      router.push('/unauthorized');
      return;
    }

    loadAppraisal();
  }, [user, params.id]);

  const loadAppraisal = async () => {
    try {
      setIsLoading(true);
      const appraisalData = await api.getAppraisal(Number(params.id));
      setAppraisal(appraisalData);
      setTemplate(appraisalData.template);

      // Load existing ratings
      const ratingsData = await api.getRatings(Number(params.id));
      const ratingsMap: Record<number, any> = {};
      ratingsData.forEach((r: Rating) => {
        ratingsMap[r.indicator] = {
          employee_score: r.employee_score,
          employee_comment: r.employee_comment,
          supervisor_score: r.supervisor_score,
          supervisor_comment: r.supervisor_comment,
        };
      });
      setRatings(ratingsMap);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to load appraisal');
    } finally {
      setIsLoading(false);
    }
  };

  const handleRatingChange = (indicatorId: number, field: string, value: any) => {
    setRatings((prev) => ({
      ...prev,
      [indicatorId]: {
        ...prev[indicatorId],
        [field]: value,
      },
    }));
  };

  const handleSubmit = async (submitForDirector = false) => {
    try {
      setIsSubmitting(true);
      setError('');

      // Bulk update ratings
      const ratingsArray = Object.entries(ratings).map(([indicatorId, data]) => ({
        indicator: Number(indicatorId),
        supervisor_score: data.supervisor_score,
        supervisor_comment: data.supervisor_comment,
      }));

      await api.bulkUpdateRatings(Number(params.id), { ratings: ratingsArray });

      if (submitForDirector) {
        await api.submitAppraisal(Number(params.id));
        setSuccess(true);
        setTimeout(() => router.push('/supervisor/dashboard'), 2000);
      } else {
        alert('Draft saved successfully');
      }
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to save appraisal');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleReturn = async () => {
    if (!returnComment.trim()) {
      setError('Please provide a reason for returning the appraisal');
      return;
    }

    try {
      setIsSubmitting(true);
      await api.returnAppraisal(Number(params.id), returnComment);
      setShowReturnDialog(false);
      setSuccess(true);
      setTimeout(() => router.push('/supervisor/dashboard'), 2000);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to return appraisal');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isLoading) {
    return (
      <DashboardLayout title="Supervisor Review">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-900"></div>
        </div>
      </DashboardLayout>
    );
  }

  if (error && !appraisal) {
    return (
      <DashboardLayout title="Supervisor Review">
        <div className="bg-red-50 border border-red-200 rounded-md p-4">
          <p className="text-red-800">{error}</p>
        </div>
      </DashboardLayout>
    );
  }

  if (success) {
    return (
      <DashboardLayout title="Supervisor Review">
        <div className="bg-green-50 border border-green-200 rounded-md p-6">
          <div className="flex items-center space-x-3">
            <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
            <div>
              <h3 className="text-lg font-semibold text-green-800">Review Completed</h3>
              <p className="text-green-700">The appraisal has been submitted for director review.</p>
            </div>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  const isReadOnly = appraisal?.status === 'completed' || appraisal?.status === 'director_review';

  return (
    <DashboardLayout title={`Supervisor Review - ${template?.name}`}>
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-md p-4 mb-6">
          <p className="text-red-800">{error}</p>
        </div>
      )}

      {/* Appraisal Info */}
      <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6 mb-6">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <p className="text-sm text-slate-600">Employee</p>
            <p className="font-medium text-slate-900">
              {appraisal?.employee.first_name} {appraisal?.employee.last_name}
            </p>
          </div>
          <div>
            <p className="text-sm text-slate-600">Period</p>
            <p className="font-medium text-slate-900">
              {appraisal?.period_start && new Date(appraisal.period_start).toLocaleDateString()} -{' '}
              {appraisal?.period_end && new Date(appraisal.period_end).toLocaleDateString()}
            </p>
          </div>
          <div>
            <p className="text-sm text-slate-600">Status</p>
            <p className="font-medium text-slate-900 capitalize">{appraisal?.status?.replace('_', ' ')}</p>
          </div>
          <div>
            <p className="text-sm text-slate-600">Employee Self-Score</p>
            <p className="font-medium text-slate-900">
              {appraisal?.employee_score ? appraisal.employee_score.toFixed(1) : '-'}
            </p>
          </div>
        </div>
      </div>

      {template?.sections.map((section) => (
        <div key={section.id} className="bg-white rounded-lg shadow-sm border border-slate-200 p-6 mb-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-2">{section.name}</h3>
          {section.description && <p className="text-sm text-slate-600 mb-4">{section.description}</p>}
          <p className="text-sm text-slate-500 mb-4">Weight: {section.weight}%</p>

          <div className="space-y-6">
            {section.indicators.map((indicator) => (
              <div key={indicator.id} className="border-t border-slate-200 pt-4">
                <h4 className="font-medium text-slate-900 mb-2">{indicator.criterion}</h4>
                {indicator.description && (
                  <p className="text-sm text-slate-600 mb-3">{indicator.description}</p>
                )}
                <p className="text-sm text-slate-500 mb-3">Max Score: {indicator.max_score}</p>

                {/* Employee Assessment */}
                <div className="bg-slate-50 rounded-md p-4 mb-4">
                  <h5 className="text-sm font-medium text-slate-700 mb-2">Employee Self-Assessment</h5>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <p className="text-sm text-slate-600">Score: {ratings[indicator.id]?.employee_score || '-'}</p>
                    </div>
                    <div>
                      <p className="text-sm text-slate-600">
                        Comment: {ratings[indicator.id]?.employee_comment || 'No comment'}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Supervisor Assessment */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">
                      Your Score (0-{indicator.max_score})
                    </label>
                    <input
                      type="number"
                      min="0"
                      max={indicator.max_score}
                      step="0.1"
                      value={ratings[indicator.id]?.supervisor_score || ''}
                      onChange={(e) =>
                        handleRatingChange(indicator.id, 'supervisor_score', parseFloat(e.target.value) || 0)
                      }
                      disabled={isReadOnly}
                      className="w-full px-3 py-2 border border-slate-300 rounded-md focus:ring-2 focus:ring-blue-900 focus:border-blue-900 disabled:bg-slate-100"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">
                      Your Comments
                    </label>
                    <textarea
                      value={ratings[indicator.id]?.supervisor_comment || ''}
                      onChange={(e) =>
                        handleRatingChange(indicator.id, 'supervisor_comment', e.target.value)
                      }
                      disabled={isReadOnly}
                      rows={2}
                      className="w-full px-3 py-2 border border-slate-300 rounded-md focus:ring-2 focus:ring-blue-900 focus:border-blue-900 disabled:bg-slate-100"
                      placeholder="Add your assessment comments..."
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}

      <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6 mb-6">
        <h3 className="text-lg font-semibold text-slate-900 mb-4">Overall Comments</h3>
        <textarea
          value={overallComment}
          onChange={(e) => setOverallComment(e.target.value)}
          disabled={isReadOnly}
          rows={4}
          className="w-full px-3 py-2 border border-slate-300 rounded-md focus:ring-2 focus:ring-blue-900 focus:border-blue-900 disabled:bg-slate-100"
          placeholder="Add any overall comments about the employee's performance..."
        />
      </div>

      {!isReadOnly && (
        <div className="flex justify-end space-x-4">
          <button
            onClick={() => setShowReturnDialog(true)}
            disabled={isSubmitting}
            className="px-4 py-2 border border-red-300 text-red-700 rounded-md hover:bg-red-50 transition-colors disabled:opacity-50"
          >
            Return to Employee
          </button>
          <button
            onClick={() => handleSubmit(false)}
            disabled={isSubmitting}
            className="px-4 py-2 border border-slate-300 rounded-md text-slate-700 hover:bg-slate-50 transition-colors disabled:opacity-50"
          >
            Save Draft
          </button>
          <button
            onClick={() => handleSubmit(true)}
            disabled={isSubmitting}
            className="px-4 py-2 bg-blue-900 text-white rounded-md hover:bg-blue-800 transition-colors disabled:opacity-50"
          >
            {isSubmitting ? 'Submitting...' : 'Submit to Director'}
          </button>
        </div>
      )}

      {/* Return Dialog */}
      {showReturnDialog && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
            <h3 className="text-lg font-semibold text-slate-900 mb-4">Return Appraisal to Employee</h3>
            <p className="text-sm text-slate-600 mb-4">
              Please provide a reason for returning this appraisal to the employee for revision.
            </p>
            <textarea
              value={returnComment}
              onChange={(e) => setReturnComment(e.target.value)}
              rows={4}
              className="w-full px-3 py-2 border border-slate-300 rounded-md focus:ring-2 focus:ring-blue-900 focus:border-blue-900 mb-4"
              placeholder="Explain why you are returning this appraisal..."
            />
            <div className="flex justify-end space-x-3">
              <button
                onClick={() => setShowReturnDialog(false)}
                className="px-4 py-2 border border-slate-300 rounded-md text-slate-700 hover:bg-slate-50 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleReturn}
                disabled={isSubmitting}
                className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 transition-colors disabled:opacity-50"
              >
                {isSubmitting ? 'Returning...' : 'Return'}
              </button>
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
