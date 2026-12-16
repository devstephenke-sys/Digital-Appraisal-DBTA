'use client';

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { DashboardStats, SupervisorWorkload, Appraisal } from '@/types';
import { DashboardLayout } from '@/components/layout/dashboard-layout';
import Link from 'next/link';
import { useAppStore } from '@/lib/store';
import jsPDF from 'jspdf';
import autoTable from 'jspdf-autotable';
import * as XLSX from 'xlsx';

export default function DirectorDashboard() {
  const user = useAppStore((state) => state.user);
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [workload, setWorkload] = useState<SupervisorWorkload[]>([]);
  const [recentAppraisals, setRecentAppraisals] = useState<Appraisal[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (user?.role !== 'director') {
      window.location.href = '/unauthorized';
      return;
    }

    loadData();
  }, [user]);

  const loadData = async () => {
    try {
      setIsLoading(true);
      const [statsData, workloadData, appraisalsData] = await Promise.all([
        api.getDashboardStats(),
        api.getSupervisorWorkload(),
        api.getAppraisals({ limit: 10, ordering: '-updated_at' }),
      ]);

      setStats(statsData);
      setWorkload(workloadData);
      setRecentAppraisals(apraisalsData.results || appraisalsData);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load dashboard data');
    } finally {
      setIsLoading(false);
    }
  };

  const exportToCSV = (data: any[], filename: string) => {
    if (!data.length) return;

    const headers = Object.keys(data[0]);
    const csvContent = [
      headers.join(','),
      ...data.map((row) => headers.map((header) => JSON.stringify(row[header] ?? '')).join(',')),
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const exportToPDF = () => {
    const doc = new jsPDF();
    
    doc.setFontSize(18);
    doc.text('DBTA Digital Appraisal System', 14, 20);
    
    doc.setFontSize(12);
    doc.text('Director Dashboard Statistics', 14, 30);
    
    doc.setFontSize(10);
    doc.text(`Generated: ${new Date().toLocaleString()}`, 14, 40);
    
    let yPosition = 55;
    
    // Statistics
    doc.setFontSize(12);
    doc.text('Statistics', 14, yPosition);
    yPosition += 10;
    
    if (stats) {
      doc.setFontSize(10);
      doc.text(`Total Employees: ${stats.total_employees}`, 20, yPosition);
      yPosition += 7;
      doc.text(`Self Assessments Submitted: ${stats.self_assessments_submitted}`, 20, yPosition);
      yPosition += 7;
      doc.text(`Supervisor Assessments In Progress: ${stats.supervisor_assessments_in_progress}`, 20, yPosition);
      yPosition += 7;
      doc.text(`Pending Approval: ${stats.pending_approval}`, 20, yPosition);
      yPosition += 7;
      doc.text(`Finalized: ${stats.finalized}`, 20, yPosition);
      yPosition += 7;
      doc.text(`Returned: ${stats.returned}`, 20, yPosition);
      yPosition += 7;
      doc.text(`Overdue: ${stats.overdue}`, 20, yPosition);
      yPosition += 15;
    }
    
    // Supervisor Workload
    doc.setFontSize(12);
    doc.text('Supervisor Workload', 14, yPosition);
    yPosition += 10;
    
    if (workload.length > 0) {
      const tableData = workload.map(w => [
        w.supervisor_name,
        w.total_assigned.toString(),
        w.completed.toString(),
        w.in_progress.toString(),
        w.pending.toString(),
        w.overdue.toString()
      ]);
      
      autoTable(doc, {
        head: [['Supervisor', 'Total Assigned', 'Completed', 'In Progress', 'Pending', 'Overdue']],
        body: tableData,
        startY: yPosition,
        theme: 'grid',
        headStyles: { fillColor: [30, 58, 138], textColor: 255 },
      });
    }
    
    doc.save('dashboard-statistics.pdf');
  };

  const exportToExcel = () => {
    const workbook = XLSX.utils.book_new();
    
    // Statistics sheet
    if (stats) {
      const statsData = [
        ['Metric', 'Value'],
        ['Total Employees', stats.total_employees],
        ['Self Assessments Submitted', stats.self_assessments_submitted],
        ['Supervisor Assessments In Progress', stats.supervisor_assessments_in_progress],
        ['Pending Approval', stats.pending_approval],
        ['Finalized', stats.finalized],
        ['Returned', stats.returned],
        ['Overdue', stats.overdue],
      ];
      const statsSheet = XLSX.utils.aoa_to_sheet(statsData);
      XLSX.utils.book_append_sheet(workbook, statsSheet, 'Statistics');
    }
    
    // Supervisor Workload sheet
    if (workload.length > 0) {
      const workloadData = workload.map(w => ({
        Supervisor: w.supervisor_name,
        'Total Assigned': w.total_assigned,
        Completed: w.completed,
        'In Progress': w.in_progress,
        Pending: w.pending,
        Overdue: w.overdue,
      }));
      const workloadSheet = XLSX.utils.json_to_sheet(workloadData);
      XLSX.utils.book_append_sheet(workbook, workloadSheet, 'Supervisor Workload');
    }
    
    // Recent Appraisals sheet
    if (recentAppraisals.length > 0) {
      const appraisalsData = recentAppraisals.map(a => ({
        Employee: a.employee_name,
        Template: a.template_name,
        Status: a.status,
        'Updated At': a.updated_at,
      }));
      const appraisalsSheet = XLSX.utils.json_to_sheet(appraisalsData);
      XLSX.utils.book_append_sheet(workbook, appraisalsSheet, 'Recent Appraisals');
    }
    
    XLSX.writeFile(workbook, 'dashboard-data.xlsx');
  };

  if (isLoading) {
    return (
      <DashboardLayout title="Director Dashboard">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-900"></div>
        </div>
      </DashboardLayout>
    );
  }

  if (error) {
    return (
      <DashboardLayout title="Director Dashboard">
        <div className="bg-red-50 border border-red-200 rounded-md p-4">
          <p className="text-red-800">{error}</p>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout title="Director Dashboard">
      <div className="mb-6 flex justify-between items-center">
        <div className="flex space-x-2">
          <button
            onClick={exportToPDF}
            className="bg-red-700 text-white px-4 py-2 rounded-md hover:bg-red-600"
          >
            Export PDF
          </button>
          <button
            onClick={exportToExcel}
            className="bg-green-700 text-white px-4 py-2 rounded-md hover:bg-green-600"
          >
            Export Excel
          </button>
          <button
            onClick={() => exportToCSV([stats], 'dashboard-stats.csv')}
            className="bg-blue-700 text-white px-4 py-2 rounded-md hover:bg-blue-600"
          >
            Export CSV
          </button>
        </div>
        <div className="flex space-x-4">
          <Link
            href="/director/users"
            className="bg-slate-700 text-white px-4 py-2 rounded-md hover:bg-slate-600"
          >
            User Management
          </Link>
          <Link
            href="/director/cycles"
            className="bg-blue-700 text-white px-4 py-2 rounded-md hover:bg-blue-600"
          >
            Cycle Management
          </Link>
          <Link
            href="/director/templates"
            className="bg-teal-700 text-white px-4 py-2 rounded-md hover:bg-teal-600"
          >
            Template Management
          </Link>
          <Link
            href="/director/supervisor-evaluations"
            className="bg-purple-900 text-white px-4 py-2 rounded-md hover:bg-purple-800"
          >
            Section D: Supervisor Evaluations
          </Link>
        </div>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-600">Total Employees</p>
              <p className="text-3xl font-bold text-slate-900 mt-2">{stats?.total_employees || 0}</p>
            </div>
            <div className="p-3 bg-blue-100 rounded-full">
              <svg className="w-6 h-6 text-blue-900" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
              </svg>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-600">Self Assessments</p>
              <p className="text-3xl font-bold text-blue-600 mt-2">{stats?.self_assessments_submitted || 0}</p>
            </div>
            <div className="p-3 bg-blue-100 rounded-full">
              <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-600">Pending Approval</p>
              <p className="text-3xl font-bold text-yellow-600 mt-2">{stats?.pending_approval || 0}</p>
            </div>
            <div className="p-3 bg-yellow-100 rounded-full">
              <svg className="w-6 h-6 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-600">Finalized</p>
              <p className="text-3xl font-bold text-green-600 mt-2">{stats?.finalized || 0}</p>
            </div>
            <div className="p-3 bg-green-100 rounded-full">
              <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
          </div>
        </div>
      </div>

      {/* Additional Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-600">Supervisor Reviews in Progress</p>
              <p className="text-2xl font-bold text-purple-600 mt-2">{stats?.supervisor_assessments_in_progress || 0}</p>
            </div>
            <div className="p-3 bg-purple-100 rounded-full">
              <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-600">Returned for Revision</p>
              <p className="text-2xl font-bold text-orange-600 mt-2">{stats?.returned || 0}</p>
            </div>
            <div className="p-3 bg-orange-100 rounded-full">
              <svg className="w-6 h-6 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-slate-600">Overdue</p>
              <p className="text-2xl font-bold text-red-600 mt-2">{stats?.overdue || 0}</p>
            </div>
            <div className="p-3 bg-red-100 rounded-full">
              <svg className="w-6 h-6 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
            </div>
          </div>
        </div>
      </div>

      {/* Supervisor Workload */}
      <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6 mb-8">
        <h2 className="text-lg font-semibold text-slate-900 mb-4">Supervisor Workload</h2>
        {workload.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200">
              <thead>
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Supervisor
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Total Assigned
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Completed
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    In Progress
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Pending
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Overdue
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {workload.map((item) => (
                  <tr key={item.supervisor_id}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-900">
                      {item.supervisor_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-900">
                      {item.total_assigned}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-green-600 font-medium">
                      {item.completed}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-purple-600 font-medium">
                      {item.in_progress}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-yellow-600 font-medium">
                      {item.pending}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-red-600 font-medium">
                      {item.overdue}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-sm text-slate-500">No workload data available</p>
        )}
      </div>

      {/* Recent Appraisals */}
      <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6">
        <h2 className="text-lg font-semibold text-slate-900 mb-4">Recent Appraisals</h2>
        {recentAppraisals.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200">
              <thead>
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Employee
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Template
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase tracking-wider">
                    Updated
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {recentAppraisals.map((appraisal) => (
                  <tr key={appraisal.id}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-900">
                      {appraisal.employee_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600">
                      {appraisal.template_name}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                        appraisal.status === 'FINALIZED' ? 'bg-green-100 text-green-800' :
                        appraisal.status === 'PENDING_APPROVAL' ? 'bg-yellow-100 text-yellow-800' :
                        appraisal.status === 'SELF_SUBMITTED' ? 'bg-blue-100 text-blue-800' :
                        appraisal.status === 'RETURNED' ? 'bg-orange-100 text-orange-800' :
                        'bg-slate-100 text-slate-800'
                      }`}>
                        {appraisal.status.replace(/_/g, ' ')}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600">
                      {appraisal.updated_at ? new Date(appraisal.updated_at).toLocaleDateString() : '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-sm text-slate-500">No recent appraisals</p>
        )}
      </div>
    </DashboardLayout>
  );
}
