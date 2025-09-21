# VidyaPramanik - Academic Certificate Verification Platform

A production-ready MVP for fake academic certificate detection & verification that integrates ML tamper-detection, blockchain anchored hashes, and human-friendly Forensic Trust Reports.

## 🎯 Problem Statement

With increasing digitization, fake and forged degrees are being used for jobs, admissions, and government schemes. Manual verification is slow, inconsistent, and prone to manipulation. VidyaPramanik provides a secure, automated, scalable platform to verify and authenticate academic credentials in real time.

## ✨ Key Features

- **ML-Powered Verification**: Detect tampering, forgery, and anomalies using computer vision
- **Blockchain Anchoring**: Tamper-proof certificate hash storage on Ethereum Sepolia
- **Proof-of-Authenticity Score**: Single metric (0-100%) combining ML + blockchain + historical data
- **Forensic Trust Report**: Detailed HTML/PDF reports with visual diff overlays
- **Real-time Verification**: Sub-10 second verification with comprehensive analysis
- **Institution Integration**: Bulk upload and anchoring capabilities for universities

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend│    │   FastAPI Backend│    │   ML Services   │
│                 │    │                 │    │                 │
│ • Upload UI     │◄──►│ • /verify       │◄──►│ • Layout Model  │
│ • Report Viewer │    │ • /status       │    │ • Photo Model   │
│ • Dashboard     │    │ • /anchor       │    │ • Seal Model    │
└─────────────────┘    │ • /report       │    │ • Signature     │
                       └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Blockchain    │
                       │                 │
                       │ • Smart Contract│
                       │ • Hash Storage  │
                       │ • Verification  │
                       └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 18+ (for blockchain scripts)
- Python 3.9+ (for ML services)

### Installation

1. **Clone and setup**:
```bash
git clone <repository-url>
cd EduBlockVerify
cp .env.example .env
# Edit .env with your configuration
```

2. **Start all services**:
```bash
docker-compose up -d
```

3. **Access the application**:
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs
- ML Services: http://localhost:8001-8004

### Manual Setup (Development)

1. **Backend API**:
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

2. **ML Services**:
```bash
cd ml_services
pip install -r requirements.txt
python layout_service.py &
python photo_service.py &
python seal_service.py &
python signature_service.py &
```

3. **Frontend**:
```bash
cd frontend
npm install
npm start
```

4. **Blockchain** (Optional - uses testnet):
```bash
cd blockchain
npm install
npx hardhat compile
npx hardhat run scripts/deploy.js --network mumbai
```

## 📊 Proof-of-Authenticity Score

The unique MVP feature that combines multiple verification factors:

- **Blockchain Verification** (50% weight): Certificate hash anchored on-chain
- **ML Anomaly Detection** (30% weight): Layout, photo, seal, signature analysis
- **Historical Verification Trends** (20% weight): Institution reputation and patterns

**Score Interpretation**:
- ✅ **90-100%**: High Confidence Genuine
- ⚠️ **50-89%**: Suspicious - Needs Manual Review  
- ❌ **<50%**: Likely Fake

## 🔧 API Endpoints

### Core Verification
- `POST /verify` - Upload certificate for verification
- `GET /status/{verification_id}` - Check verification status
- `GET /report/{verification_id}` - Download forensic report

### Blockchain Operations
- `POST /anchor` - Anchor certificate hash (institution-only)
- `GET /lookup/{cert_hash}` - Verify blockchain anchor

### Institution Management
- `POST /issuer/upload` - Bulk certificate registry upload
- `GET /issuer/dashboard` - Institution analytics

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# Acceptance tests
pytest tests/acceptance/

# End-to-end tests
npm test --prefix frontend
```

## 📁 Project Structure

```
VidyaPramanik/
├── backend/                 # FastAPI backend
│   ├── api/                # API routes
│   ├── core/               # Core business logic
│   ├── models/             # Database models
│   ├── services/           # Service layer
│   └── utils/              # Utilities
├── ml_services/            # ML microservices
│   ├── layout_service.py   # Layout verification
│   ├── photo_service.py    # Photo verification
│   ├── seal_service.py     # Seal verification
│   └── signature_service.py # Signature verification
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   └── services/       # API services
│   └── public/
├── blockchain/             # Smart contracts & scripts
│   ├── contracts/          # Solidity contracts
│   ├── scripts/            # Deployment scripts
│   └── test/               # Contract tests
├── database/               # Database schemas & migrations
├── tests/                  # Test suite
│   ├── unit/               # Unit tests
│   ├── integration/        # Integration tests
│   └── acceptance/         # Acceptance tests
├── sample_data/            # Sample certificates
│   ├── genuine/            # Authentic certificates
│   └── forged/             # Tampered certificates
├── docker-compose.yml      # Container orchestration
├── Dockerfile.*            # Container definitions
└── README.md              # This file
```

## 🔒 Security & Privacy

- **Data Encryption**: All uploaded files encrypted at rest
- **API Authentication**: JWT-based authentication for sensitive endpoints
- **Privacy Compliance**: GDPR-style data handling with retention policies
- **Secure Storage**: Certificate hashes only stored on blockchain, not raw data

## 🎬 Demo Script (3 minutes)

1. **Problem Introduction** (15s): Show fake certificate problem
2. **Forged Certificate Demo** (45s): Upload tampered cert → high risk score + heatmap
3. **Genuine Certificate Demo** (45s): Upload anchored cert → low risk + blockchain proof
4. **Institution Workflow** (30s): Bulk upload and anchor process
5. **Dashboard Analytics** (30s): Fraud trends and duplicate detection

## 🚀 Future Roadmap

- **Mobile App**: iOS/Android verification apps
- **AI Enhancement**: Advanced deep learning models
- **Multi-chain Support**: Ethereum, Polygon, other EVM chains
- **Government Integration**: Direct API integration with government databases
- **Legal Pack Generator**: Automated complaint templates and evidence bundles

## 📄 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📞 Support

For questions and support:
- Create an issue on GitHub
- Email: support@edublockverify.com
- Documentation: https://docs.edublockverify.com
