import React, { useState, useEffect } from 'react';
import { BarChart3, Shield, Upload, CheckCircle, AlertTriangle, TrendingUp, Users, FileText } from 'lucide-react';
import axios from 'axios';

const Dashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      // Simulate API call - replace with actual endpoint
      const mockData = {
        institution: {
          name: "University of Technology",
          code: "UTECH001",
          total_certificates: 1250,
          verified_certificates: 1180
        },
        statistics: {
          total_certificates: 1250,
          anchored_certificates: 980,
          anchoring_rate: 78.4
        },
        recent_certificates: [
          {
            cert_id: "CERT-2024-001",
            student_name: "John Doe",
            course: "Computer Science",
            issue_date: "2024-01-15",
            is_anchored: true
          },
          {
            cert_id: "CERT-2024-002", 
            student_name: "Jane Smith",
            course: "Engineering",
            issue_date: "2024-01-14",
            is_anchored: false
          }
        ],
        verification_trends: {
          monthly_verifications: [45, 52, 38, 67, 89, 95, 78],
          success_rate: 94.4,
          average_score: 87.3
        },
        blockchain_stats: {
          total_anchors: 980,
          pending_transactions: 5,
          gas_used_total: 125000
        }
      };
      
      setDashboardData(mockData);
      setLoading(false);
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (!dashboardData) {
    return (
      <div className="text-center py-12">
        <AlertTriangle className="h-12 w-12 text-danger-600 mx-auto mb-4" />
        <h2 className="text-2xl font-semibold text-gray-900 mb-2">Failed to Load Dashboard</h2>
        <p className="text-gray-600">Please try refreshing the page or contact support.</p>
      </div>
    );
  }

  const tabs = [
    { id: 'overview', label: 'Overview', icon: <BarChart3 className="h-5 w-5" /> },
    { id: 'certificates', label: 'Certificates', icon: <FileText className="h-5 w-5" /> },
    { id: 'blockchain', label: 'Blockchain', icon: <Shield className="h-5 w-5" /> }
  ];

  return (
    <div className="max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Institution Dashboard
        </h1>
        <p className="text-gray-600">
          Welcome back, {dashboardData.institution.name}
        </p>
      </div>

      {/* Institution Info */}
      <div className="card mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold text-gray-900">
              {dashboardData.institution.name}
            </h2>
            <p className="text-gray-600">
              Institution Code: {dashboardData.institution.code}
            </p>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold text-primary-600">
              {dashboardData.institution.total_certificates}
            </div>
            <div className="text-sm text-gray-600">Total Certificates</div>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200 mb-8">
        <nav className="-mb-px flex space-x-8">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center space-x-2 py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === tab.id
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              {tab.icon}
              <span>{tab.label}</span>
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && (
        <div className="space-y-8">
          {/* Stats Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="card text-center">
              <div className="text-3xl font-bold text-primary-600 mb-2">
                {dashboardData.statistics.total_certificates}
              </div>
              <div className="text-gray-600">Total Certificates</div>
            </div>
            <div className="card text-center">
              <div className="text-3xl font-bold text-success-600 mb-2">
                {dashboardData.statistics.anchored_certificates}
              </div>
              <div className="text-gray-600">Anchored</div>
            </div>
            <div className="card text-center">
              <div className="text-3xl font-bold text-warning-600 mb-2">
                {dashboardData.statistics.anchoring_rate}%
              </div>
              <div className="text-gray-600">Anchoring Rate</div>
            </div>
            <div className="card text-center">
              <div className="text-3xl font-bold text-info-600 mb-2">
                {dashboardData.verification_trends.success_rate}%
              </div>
              <div className="text-gray-600">Success Rate</div>
            </div>
          </div>

          {/* Recent Certificates */}
          <div className="card">
            <h3 className="text-xl font-semibold mb-4">Recent Certificates</h3>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Certificate ID
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Student Name
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Course
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Issue Date
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {dashboardData.recent_certificates.map((cert, index) => (
                    <tr key={index}>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        {cert.cert_id}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {cert.student_name}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {cert.course}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {new Date(cert.issue_date).toLocaleDateString()}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        {cert.is_anchored ? (
                          <span className="status-badge status-success">
                            <CheckCircle className="h-3 w-3 mr-1" />
                            Anchored
                          </span>
                        ) : (
                          <span className="status-badge status-warning">
                            <AlertTriangle className="h-3 w-3 mr-1" />
                            Pending
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'certificates' && (
        <div className="card">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-semibold">All Certificates</h3>
            <button className="btn-primary">
              <Upload className="h-4 w-4 mr-2" />
              Bulk Upload
            </button>
          </div>
          <div className="text-center py-12 text-gray-500">
            Certificate management interface would be implemented here
          </div>
        </div>
      )}

      {activeTab === 'blockchain' && (
        <div className="space-y-6">
          <div className="card">
            <h3 className="text-xl font-semibold mb-4">Blockchain Statistics</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="text-center">
                <div className="text-2xl font-bold text-primary-600 mb-2">
                  {dashboardData.blockchain_stats.total_anchors}
                </div>
                <div className="text-gray-600">Total Anchors</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-warning-600 mb-2">
                  {dashboardData.blockchain_stats.pending_transactions}
                </div>
                <div className="text-gray-600">Pending Transactions</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-info-600 mb-2">
                  {dashboardData.blockchain_stats.gas_used_total.toLocaleString()}
                </div>
                <div className="text-gray-600">Total Gas Used</div>
              </div>
            </div>
          </div>
          
          <div className="card">
            <h3 className="text-xl font-semibold mb-4">Blockchain Actions</h3>
            <div className="space-y-4">
              <button className="btn-primary w-full">
                <Shield className="h-4 w-4 mr-2" />
                Anchor New Certificates
              </button>
              <button className="btn-secondary w-full">
                <TrendingUp className="h-4 w-4 mr-2" />
                View Transaction History
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
