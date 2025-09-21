import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, Image, AlertCircle, CheckCircle, Clock, ExternalLink } from 'lucide-react';
import toast from 'react-hot-toast';
import axios from 'axios';

const Verify = () => {
  const [file, setFile] = useState(null);
  const [verificationId, setVerificationId] = useState(null);
  const [verificationStatus, setVerificationStatus] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isVerifying, setIsVerifying] = useState(false);

  const onDrop = useCallback((acceptedFiles) => {
    const uploadedFile = acceptedFiles[0];
    if (uploadedFile) {
      setFile(uploadedFile);
      setVerificationStatus(null);
      setVerificationId(null);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'image/*': ['.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tiff']
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    multiple: false
  });

  const handleVerify = async () => {
    if (!file) {
      toast.error('Please select a file first');
      return;
    }

    setIsUploading(true);
    setIsVerifying(true);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await axios.post('/api/v1/verification/verify', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      const { verification_id } = response.data;
      setVerificationId(verification_id);
      toast.success('Verification started successfully!');

      // Start polling for status
      pollVerificationStatus(verification_id);

    } catch (error) {
      console.error('Verification error:', error);
      toast.error('Failed to start verification. Please try again.');
      setIsUploading(false);
      setIsVerifying(false);
    }
  };

  const pollVerificationStatus = async (id) => {
    const pollInterval = setInterval(async () => {
      try {
        const response = await axios.get(`/api/v1/verification/status/${id}`);
        const status = response.data;

        setVerificationStatus(status);

        if (status.status === 'completed') {
          setIsVerifying(false);
          setIsUploading(false);
          clearInterval(pollInterval);
          toast.success('Verification completed!');
        } else if (status.status === 'failed') {
          setIsVerifying(false);
          setIsUploading(false);
          clearInterval(pollInterval);
          toast.error('Verification failed. Please try again.');
        }
      } catch (error) {
        console.error('Status polling error:', error);
        setIsVerifying(false);
        setIsUploading(false);
        clearInterval(pollInterval);
        toast.error('Failed to check verification status.');
      }
    }, 2000); // Poll every 2 seconds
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

  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Certificate Verification
        </h1>
        <p className="text-xl text-gray-600">
          Upload a certificate to verify its authenticity using ML and blockchain technology
        </p>
      </div>

      {/* Upload Section */}
      <div className="card mb-8">
        <h2 className="text-2xl font-semibold mb-6">Upload Certificate</h2>
        
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
            isDragActive
              ? 'border-primary-500 bg-primary-50'
              : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
          }`}
        >
          <input {...getInputProps()} />
          
          {file ? (
            <div className="space-y-4">
              <div className="flex items-center justify-center space-x-2">
                {file.type === 'application/pdf' ? (
                  <FileText className="h-8 w-8 text-red-500" />
                ) : (
                  <Image className="h-8 w-8 text-blue-500" />
                )}
                <span className="text-lg font-medium">{file.name}</span>
              </div>
              <p className="text-gray-500">
                {(file.size / 1024 / 1024).toFixed(2)} MB
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              <Upload className="h-12 w-12 text-gray-400 mx-auto" />
              <div>
                <p className="text-lg font-medium text-gray-700">
                  {isDragActive ? 'Drop the file here' : 'Drag & drop a certificate here'}
                </p>
                <p className="text-gray-500 mt-2">
                  or click to select a file
                </p>
              </div>
              <p className="text-sm text-gray-400">
                Supports PDF, PNG, JPG, JPEG, WEBP, BMP, TIFF (max 10MB)
              </p>
            </div>
          )}
        </div>

        {file && (
          <div className="mt-6 text-center">
            <button
              onClick={handleVerify}
              disabled={isUploading || isVerifying}
              className="btn-primary text-lg px-8 py-3 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isUploading || isVerifying ? (
                <>
                  <Clock className="h-5 w-5 mr-2 animate-spin" />
                  {isUploading ? 'Uploading...' : 'Verifying...'}
                </>
              ) : (
                'Verify Certificate'
              )}
            </button>
          </div>
        )}
      </div>

      {/* Verification Results */}
      {verificationStatus && (
        <div className="card">
          <h2 className="text-2xl font-semibold mb-6">Verification Results</h2>
          
          {verificationStatus.status === 'processing' && (
            <div className="text-center py-8">
              <Clock className="h-12 w-12 text-primary-600 mx-auto mb-4 animate-spin" />
              <p className="text-lg text-gray-600">Verification in progress...</p>
              <p className="text-sm text-gray-500 mt-2">
                This may take a few moments while we analyze your certificate
              </p>
            </div>
          )}

          {verificationStatus.status === 'completed' && (
            <div className="space-y-6">
              {/* Overall Score */}
              <div className="text-center">
                <div className={`text-6xl font-bold ${getScoreColor(verificationStatus.authenticity_score)}`}>
                  {verificationStatus.authenticity_score?.toFixed(1)}%
                </div>
                <div className={`status-badge ${getScoreBadge(verificationStatus.authenticity_score)} mt-2`}>
                  {getRiskLevel(verificationStatus.authenticity_score)}
                </div>
              </div>

              {/* ML Scores */}
              <div>
                <h3 className="text-xl font-semibold mb-4">ML Analysis Results</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <h4 className="font-medium text-gray-700">Layout</h4>
                    <div className={`text-2xl font-bold ${getScoreColor((1 - verificationStatus.layout_score) * 100)}`}>
                      {((1 - verificationStatus.layout_score) * 100)?.toFixed(1)}%
                    </div>
                  </div>
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <h4 className="font-medium text-gray-700">Photo</h4>
                    <div className={`text-2xl font-bold ${getScoreColor((1 - verificationStatus.photo_score) * 100)}`}>
                      {((1 - verificationStatus.photo_score) * 100)?.toFixed(1)}%
                    </div>
                  </div>
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <h4 className="font-medium text-gray-700">Seal</h4>
                    <div className={`text-2xl font-bold ${getScoreColor((1 - verificationStatus.seal_score) * 100)}`}>
                      {((1 - verificationStatus.seal_score) * 100)?.toFixed(1)}%
                    </div>
                  </div>
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <h4 className="font-medium text-gray-700">Signature</h4>
                    <div className={`text-2xl font-bold ${getScoreColor((1 - verificationStatus.signature_score) * 100)}`}>
                      {((1 - verificationStatus.signature_score) * 100)?.toFixed(1)}%
                    </div>
                  </div>
                </div>
              </div>

              {/* Blockchain Verification */}
              <div>
                <h3 className="text-xl font-semibold mb-4">Blockchain Verification</h3>
                <div className={`p-4 rounded-lg ${verificationStatus.blockchain_verified ? 'bg-success-50 border border-success-200' : 'bg-warning-50 border border-warning-200'}`}>
                  <div className="flex items-center space-x-2">
                    {verificationStatus.blockchain_verified ? (
                      <CheckCircle className="h-5 w-5 text-success-600" />
                    ) : (
                      <AlertCircle className="h-5 w-5 text-warning-600" />
                    )}
                    <span className={`font-medium ${verificationStatus.blockchain_verified ? 'text-success-800' : 'text-warning-800'}`}>
                      {verificationStatus.blockchain_verified ? 'Certificate Anchored on Blockchain' : 'Certificate Not Found on Blockchain'}
                    </span>
                  </div>
                  {verificationStatus.blockchain_tx_hash && (
                    <div className="mt-2">
                      <a
                        href={`https://sepolia.etherscan.io/tx/${verificationStatus.blockchain_tx_hash}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-sm text-primary-600 hover:text-primary-800 inline-flex items-center"
                      >
                        View on Etherscan
                        <ExternalLink className="h-3 w-3 ml-1" />
                      </a>
                    </div>
                  )}
                </div>
              </div>

              {/* Extracted Fields */}
              {verificationStatus.extracted_fields && Object.keys(verificationStatus.extracted_fields).length > 0 && (
                <div>
                  <h3 className="text-xl font-semibold mb-4">Extracted Information</h3>
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {Object.entries(verificationStatus.extracted_fields).map(([key, value]) => (
                        <div key={key}>
                          <span className="font-medium text-gray-700 capitalize">
                            {key.replace('_', ' ')}:
                          </span>
                          <span className="ml-2 text-gray-900">{value}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {/* Report Download */}
              <div className="text-center">
                <a
                  href={`/api/v1/reports/${verificationId}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn-primary inline-flex items-center"
                >
                  <FileText className="h-5 w-5 mr-2" />
                  Download Forensic Report
                </a>
              </div>
            </div>
          )}

          {verificationStatus.status === 'failed' && (
            <div className="text-center py-8">
              <AlertCircle className="h-12 w-12 text-danger-600 mx-auto mb-4" />
              <p className="text-lg text-gray-600">Verification failed</p>
              <p className="text-sm text-gray-500 mt-2">
                Please try again or contact support if the issue persists
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default Verify;
