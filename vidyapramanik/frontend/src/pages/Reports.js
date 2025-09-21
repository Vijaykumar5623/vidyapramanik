import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { FileText, Download, ExternalLink, Shield, AlertTriangle, CheckCircle } from 'lucide-react';
import axios from 'axios';

const Reports = () => {
  const { id } = useParams();
  const [reportData, setReportData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (id) {
      fetchReportData(id);
    }
  }, [id]);

  const fetchReportData = async (reportId) => {
    try {
      setLoading(true);
      const response = await axios.get(`/api/v1/reports/${reportId}/summary`);
      setReportData(response.data);
    } catch (err) {
      console.error('Failed to fetch report:', err);
      setError('Failed to load report data');
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 90) return 'text-success-600';
    if (score >= 50) return 'text-warning-600';
    return 'text-danger-600';
  };

  const getScoreBadge = (score) => {
    if (score >= 90) return 'status-success';
    if (score >= 50) return 'status-warning';
    return 'status-danger';
  };

  const getRiskLevel = (score) => {
    if (score >= 90) return 'High Confidence Genuine';
    if (score >= 50) return 'Suspicious - Needs Review';
    return 'Likely Fake';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (error || !reportData) {
    return (
      <div className="text-center py-12">
        <AlertTriangle className="h-12 w-12 text-danger-600 mx-auto mb-4" />
        <h2 className="text-2xl font-semibold text-gray-900 mb-2">Report Not Found</h2>
        <p className="text-gray-600">The requested report could not be loaded.</p>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              Forensic Trust Report
            </h1>
            <p className="text-gray-600">
              Verification ID: {reportData.verification_id}
            </p>
          </div>
          <div className="flex space-x-3">
            <a
              href={`/api/v1/reports/${id}/download?format=pdf`}
              className="btn-primary inline-flex items-center"
            >
              <Download className="h-4 w-4 mr-2" />
              Download PDF
            </a>
            <a
              href={`/api/v1/reports/${id}`}
              target="_blank"
              rel="noopener noreferrer"
              className="btn-secondary inline-flex items-center"
            >
              <ExternalLink className="h-4 w-4 mr-2" />
              View HTML
            </a>
          </div>
        </div>
      </div>

      {/* Score Display */}
      <div className="card mb-8">
        <div className="text-center">
          <div className={`text-6xl font-bold ${getScoreColor(reportData.authenticity_score)} mb-4`}>
            {reportData.authenticity_score?.toFixed(1)}%
          </div>
          <div className={`status-badge ${getScoreBadge(reportData.authenticity_score)} text-lg px-6 py-2`}>
            {getRiskLevel(reportData.authenticity_score)}
          </div>
          <p className="text-gray-600 mt-4 text-lg">
            {reportData.recommendation}
          </p>
        </div>
      </div>

      {/* ML Analysis */}
      <div className="card mb-8">
        <h2 className="text-2xl font-semibold mb-6">ML Analysis Results</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="bg-gray-50 p-6 rounded-lg text-center">
            <h3 className="font-semibold text-gray-700 mb-3">Layout Analysis</h3>
            <div className={`text-3xl font-bold ${getScoreColor((1 - reportData.ml_scores.layout) * 100)} mb-2`}>
              {((1 - reportData.ml_scores.layout) * 100)?.toFixed(1)}%
            </div>
            <p className="text-sm text-gray-600">Confidence Score</p>
          </div>
          <div className="bg-gray-50 p-6 rounded-lg text-center">
            <h3 className="font-semibold text-gray-700 mb-3">Photo Verification</h3>
            <div className={`text-3xl font-bold ${getScoreColor((1 - reportData.ml_scores.photo) * 100)} mb-2`}>
              {((1 - reportData.ml_scores.photo) * 100)?.toFixed(1)}%
            </div>
            <p className="text-sm text-gray-600">Confidence Score</p>
          </div>
          <div className="bg-gray-50 p-6 rounded-lg text-center">
            <h3 className="font-semibold text-gray-700 mb-3">Seal Detection</h3>
            <div className={`text-3xl font-bold ${getScoreColor((1 - reportData.ml_scores.seal) * 100)} mb-2`}>
              {((1 - reportData.ml_scores.seal) * 100)?.toFixed(1)}%
            </div>
            <p className="text-sm text-gray-600">Confidence Score</p>
          </div>
          <div className="bg-gray-50 p-6 rounded-lg text-center">
            <h3 className="font-semibold text-gray-700 mb-3">Signature Analysis</h3>
            <div className={`text-3xl font-bold ${getScoreColor((1 - reportData.ml_scores.signature) * 100)} mb-2`}>
              {((1 - reportData.ml_scores.signature) * 100)?.toFixed(1)}%
            </div>
            <p className="text-sm text-gray-600">Confidence Score</p>
          </div>
        </div>
      </div>

      {/* Blockchain Verification */}
      <div className="card mb-8">
        <h2 className="text-2xl font-semibold mb-6">Blockchain Verification</h2>
        <div className={`p-6 rounded-lg ${reportData.blockchain_verified ? 'bg-success-50 border border-success-200' : 'bg-warning-50 border border-warning-200'}`}>
          <div className="flex items-center space-x-3 mb-4">
            {reportData.blockchain_verified ? (
              <CheckCircle className="h-8 w-8 text-success-600" />
            ) : (
              <AlertTriangle className="h-8 w-8 text-warning-600" />
            )}
            <div>
              <h3 className={`text-xl font-semibold ${reportData.blockchain_verified ? 'text-success-800' : 'text-warning-800'}`}>
                {reportData.blockchain_verified ? 'Certificate Anchored on Blockchain' : 'Certificate Not Found on Blockchain'}
              </h3>
              <p className={`text-sm ${reportData.blockchain_verified ? 'text-success-600' : 'text-warning-600'}`}>
                {reportData.blockchain_verified 
                  ? 'This certificate has been verified and anchored on Ethereum Sepolia'
                  : 'This certificate has not been anchored to the blockchain'
                }
              </p>
            </div>
          </div>
          
          {reportData.blockchain_verified && (
            <div className="bg-white p-4 rounded-lg border">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="font-medium text-gray-700">Transaction Hash:</span>
                  <div className="font-mono text-gray-900 break-all">
                    {reportData.blockchain_tx_hash || 'N/A'}
                  </div>
                </div>
                <div>
                  <span className="font-medium text-gray-700">Block Number:</span>
                  <div className="text-gray-900">
                    {reportData.blockchain_block_number || 'N/A'}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Extracted Information */}
      {reportData.extracted_fields && Object.keys(reportData.extracted_fields).length > 0 && (
        <div className="card mb-8">
          <h2 className="text-2xl font-semibold mb-6">Extracted Certificate Information</h2>
          <div className="bg-gray-50 p-6 rounded-lg">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {Object.entries(reportData.extracted_fields).map(([key, value]) => (
                <div key={key} className="flex justify-between py-2 border-b border-gray-200 last:border-b-0">
                  <span className="font-medium text-gray-700 capitalize">
                    {key.replace('_', ' ')}:
                  </span>
                  <span className="text-gray-900">{value}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Verification Details */}
      <div className="card mb-8">
        <h2 className="text-2xl font-semibold mb-6">Verification Details</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h3 className="font-semibold text-gray-700 mb-3">Timestamps</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Created:</span>
                <span className="text-gray-900">
                  {new Date(reportData.created_at).toLocaleString()}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Completed:</span>
                <span className="text-gray-900">
                  {reportData.completed_at ? new Date(reportData.completed_at).toLocaleString() : 'N/A'}
                </span>
              </div>
            </div>
          </div>
          <div>
            <h3 className="font-semibold text-gray-700 mb-3">Risk Assessment</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Risk Level:</span>
                <span className={`font-medium ${getScoreColor(reportData.authenticity_score)}`}>
                  {reportData.risk_level?.toUpperCase()}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Recommendation:</span>
                <span className="text-gray-900 text-right">
                  {reportData.recommendation}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="text-center py-8 border-t border-gray-200">
        <div className="flex items-center justify-center space-x-2 mb-2">
          <Shield className="h-5 w-5 text-primary-600" />
          <span className="font-semibold text-gray-900">VidyaPramanik</span>
        </div>
        <p className="text-sm text-gray-600">
          Academic Certificate Verification Platform
        </p>
        <p className="text-xs text-gray-500 mt-2">
          Report ID: {reportData.verification_id} | Generated: {new Date().toLocaleString()}
        </p>
      </div>
    </div>
  );
};

export default Reports;
