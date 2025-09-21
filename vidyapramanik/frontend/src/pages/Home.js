import React from 'react';
import { Link } from 'react-router-dom';
import { Shield, Zap, Lock, BarChart3, Upload, CheckCircle, AlertTriangle, XCircle } from 'lucide-react';

const Home = () => {
  const features = [
    {
      icon: <Shield className="h-8 w-8" />,
      title: "ML-Powered Verification",
      description: "Advanced computer vision models detect tampering, forgery, and anomalies in certificates."
    },
    {
      icon: <Lock className="h-8 w-8" />,
      title: "Blockchain Anchoring",
      description: "Tamper-proof certificate hash storage on Ethereum Sepolia for immutable verification."
    },
    {
      icon: <BarChart3 className="h-8 w-8" />,
      title: "Proof-of-Authenticity Score",
      description: "Single metric combining ML analysis, blockchain verification, and historical trends."
    },
    {
      icon: <Zap className="h-8 w-8" />,
      title: "Real-time Verification",
      description: "Sub-10 second verification with comprehensive forensic analysis and reporting."
    }
  ];

  const scoreExamples = [
    {
      score: 95,
      level: "High Confidence",
      color: "success",
      icon: <CheckCircle className="h-6 w-6" />,
      description: "Certificate is genuine with blockchain verification"
    },
    {
      score: 65,
      level: "Suspicious",
      color: "warning", 
      icon: <AlertTriangle className="h-6 w-6" />,
      description: "Needs manual review - some anomalies detected"
    },
    {
      score: 25,
      level: "Likely Fake",
      color: "danger",
      icon: <XCircle className="h-6 w-6" />,
      description: "High probability of forgery - reject certificate"
    }
  ];

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="bg-gradient-to-br from-primary-600 via-primary-700 to-primary-800 text-white py-20">
        <div className="container mx-auto px-4 text-center">
          <h1 className="text-5xl md:text-6xl font-bold mb-6">
            Secure Academic Credentials with
            <span className="block text-yellow-300">VidyaPramanik</span>
          </h1>
          <p className="text-xl md:text-2xl mb-8 text-primary-100 max-w-3xl mx-auto">
            Detect fake certificates using cutting-edge ML and blockchain technology. 
            Verify academic credentials in real-time with forensic-grade analysis.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link 
              to="/verify" 
              className="btn-primary text-lg px-8 py-4 inline-flex items-center justify-center"
            >
              <Upload className="h-5 w-5 mr-2" />
              Verify Certificate Now
            </Link>
            <Link 
              to="/dashboard" 
              className="btn-secondary text-lg px-8 py-4 inline-flex items-center justify-center"
            >
              Institution Dashboard
            </Link>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Why Choose VidyaPramanik?
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Our platform combines the latest in machine learning and blockchain technology 
              to provide the most secure and accurate certificate verification available.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature, index) => (
              <div key={index} className="card text-center hover:shadow-lg transition-shadow">
                <div className="text-primary-600 mb-4 flex justify-center">
                  {feature.icon}
                </div>
                <h3 className="text-xl font-semibold mb-3 text-gray-900">
                  {feature.title}
                </h3>
                <p className="text-gray-600">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Score Examples Section */}
      <section className="py-20 bg-gray-50">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Proof-of-Authenticity Score
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Our unique scoring system provides clear, actionable insights into certificate authenticity 
              by combining multiple verification factors.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {scoreExamples.map((example, index) => (
              <div key={index} className="card text-center">
                <div className={`text-${example.color}-600 mb-4 flex justify-center`}>
                  {example.icon}
                </div>
                <div className={`text-4xl font-bold text-${example.color}-600 mb-2`}>
                  {example.score}%
                </div>
                <h3 className={`text-xl font-semibold mb-3 text-${example.color}-800`}>
                  {example.level}
                </h3>
                <p className="text-gray-600">
                  {example.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-primary-600 text-white">
        <div className="container mx-auto px-4 text-center">
          <h2 className="text-4xl font-bold mb-6">
            Ready to Secure Your Academic Credentials?
          </h2>
          <p className="text-xl mb-8 text-primary-100 max-w-2xl mx-auto">
            Join thousands of institutions and employers who trust VidyaPramanik 
            for secure, accurate certificate verification.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link 
              to="/verify" 
              className="bg-white text-primary-600 hover:bg-gray-100 font-medium py-3 px-8 rounded-lg transition-colors duration-200 text-lg"
            >
              Start Verifying Now
            </Link>
            <Link 
              to="/dashboard" 
              className="border-2 border-white text-white hover:bg-white hover:text-primary-600 font-medium py-3 px-8 rounded-lg transition-colors duration-200 text-lg"
            >
              Institution Portal
            </Link>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8 text-center">
            <div>
              <div className="text-4xl font-bold text-primary-600 mb-2">10,000+</div>
              <div className="text-gray-600">Certificates Verified</div>
            </div>
            <div>
              <div className="text-4xl font-bold text-primary-600 mb-2">500+</div>
              <div className="text-gray-600">Institutions</div>
            </div>
            <div>
              <div className="text-4xl font-bold text-primary-600 mb-2">99.9%</div>
              <div className="text-gray-600">Accuracy Rate</div>
            </div>
            <div>
              <div className="text-4xl font-bold text-primary-600 mb-2">&lt;10s</div>
              <div className="text-gray-600">Verification Time</div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Home;
