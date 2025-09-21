# VidyaPramanik - Project Summary

## 🎯 Project Overview

**VidyaPramanik** is a comprehensive academic certificate verification platform that combines Machine Learning, Blockchain technology, and modern web development to detect fake and forged academic credentials in real-time.

## 🏗️ Architecture Overview

### System Components

1. **FastAPI Backend** (`backend/`)
   - RESTful API with comprehensive endpoints
   - PostgreSQL database integration
   - Redis caching and job queues
   - Cloudflare R2 file storage
   - Ethereum Sepolia blockchain integration

2. **ML Microservices** (`ml_services/`)
   - Layout verification service (port 8001)
   - Photo verification service (port 8002)
   - Seal verification service (port 8003)
   - Signature verification service (port 8004)
   - Integrates existing ML models from Certificate-verifier-ML-model-main

3. **React Frontend** (`frontend/`)
   - Modern, responsive UI with Tailwind CSS
   - File upload with drag-and-drop
   - Real-time verification status
   - Interactive report visualization
   - Dashboard for institutions

4. **Blockchain Integration** (`blockchain/`)
   - Solidity smart contract for certificate anchoring
   - Hardhat development environment
   - Ethereum Sepolia testnet deployment
   - Scripts for anchoring and lookup

## 🔧 Key Features Implemented

### ✅ Completed Features

1. **Project Structure & Configuration**
   - Complete Docker Compose setup
   - Environment configuration for Cloudflare R2 and Ethereum Sepolia
   - Database models and schemas
   - API route structure

2. **Backend API**
   - `/verify` - Certificate verification endpoint
   - `/status/{id}` - Verification status tracking
   - `/anchor` - Blockchain certificate anchoring
   - `/report/{id}` - Forensic report generation
   - `/issuer/*` - Institution management endpoints

3. **ML Services Integration**
   - Microservice architecture for each ML model
   - Integration with existing layout, photo, seal, and signature models
   - Fallback simulation for development
   - Health check endpoints

4. **Blockchain Smart Contract**
   - CertificateAnchor.sol contract for Ethereum Sepolia
   - Institution registration and authorization
   - Certificate hash anchoring and lookup
   - Transaction history tracking
   - Deployment and interaction scripts

5. **Frontend Foundation**
   - React application with routing
   - Tailwind CSS styling system
   - Component structure
   - Toast notifications

### 🚧 In Progress

1. **Frontend Components**
   - File upload interface
   - Verification status display
   - Report visualization
   - Institution dashboard

### 📋 Pending Features

1. **Proof-of-Authenticity Score**
   - ML anomaly detection scoring (30%)
   - Blockchain verification scoring (50%)
   - Historical verification trends (20%)
   - Risk assessment and recommendations

2. **Forensic Report Generator**
   - HTML report templates
   - PDF generation with WeasyPrint
   - Visual diff overlays
   - Heatmap integration
   - Blockchain proof inclusion

3. **Database Setup**
   - PostgreSQL initialization scripts
   - Database migrations
   - Sample data generation

4. **Testing Suite**
   - Unit tests for all services
   - Integration tests
   - Acceptance tests
   - End-to-end testing

5. **Sample Data**
   - Genuine certificate samples
   - Forged certificate samples
   - Test scenarios

## 🛠️ Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Primary database
- **Redis** - Caching and job queues
- **SQLAlchemy** - ORM
- **Alembic** - Database migrations
- **Pydantic** - Data validation

### ML Services
- **OpenCV** - Computer vision
- **scikit-image** - Image processing
- **face_recognition** - Face detection
- **pytesseract** - OCR
- **pdf2image** - PDF processing

### Blockchain
- **Solidity** - Smart contract language
- **Hardhat** - Development framework
- **Ethers.js** - Blockchain interaction
- **Ethereum Sepolia** - Testnet

### Frontend
- **React 18** - UI framework
- **Tailwind CSS** - Styling
- **React Router** - Navigation
- **Axios** - HTTP client
- **React Dropzone** - File uploads

### Infrastructure
- **Docker** - Containerization
- **Cloudflare R2** - File storage
- **Nginx** - Reverse proxy

## 📁 Project Structure

```
VidyaPramanik/
├── backend/                 # FastAPI backend
│   ├── api/                # API routes
│   ├── core/               # Core configuration
│   ├── models/             # Database models
│   ├── services/           # Business logic
│   ├── schemas/            # Pydantic models
│   └── main.py            # Application entry point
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
├── blockchain/             # Smart contracts
│   ├── contracts/          # Solidity contracts
│   ├── scripts/            # Deployment scripts
│   └── test/               # Contract tests
├── docker-compose.yml      # Container orchestration
└── README.md              # Documentation
```

## 🚀 Getting Started

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for blockchain scripts)
- Python 3.9+ (for ML services)

### Quick Start
```bash
# Clone and setup
git clone <repository-url>
cd VidyaPramanik
cp env.example .env
# Edit .env with your configuration

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
# ML Services: http://localhost:8001-8004
```

### Manual Setup
```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# ML Services
cd ml_services
pip install -r requirements.txt
python layout_service.py &
python photo_service.py &
python seal_service.py &
python signature_service.py &

# Frontend
cd frontend
npm install
npm start

# Blockchain (Optional)
cd blockchain
npm install
npx hardhat compile
npx hardhat run scripts/deploy.js --network sepolia
```

## 🔒 Security Features

- **File Encryption** - All uploaded files encrypted at rest
- **API Authentication** - JWT-based authentication
- **Blockchain Verification** - Tamper-proof certificate hashing
- **Privacy Compliance** - GDPR-style data handling
- **Secure Storage** - Cloudflare R2 with access controls

## 📊 Proof-of-Authenticity Score

The unique MVP feature that combines:
- **Blockchain Verification** (50% weight) - Certificate hash anchored on-chain
- **ML Anomaly Detection** (30% weight) - Layout, photo, seal, signature analysis
- **Historical Verification Trends** (20% weight) - Institution reputation and patterns

**Score Interpretation**:
- ✅ **90-100%**: High Confidence Genuine
- ⚠️ **50-89%**: Suspicious - Needs Manual Review
- ❌ **<50%**: Likely Fake

## 🧪 Testing Strategy

### Acceptance Tests
1. **Known Anchored Certificate** - Hash in registry + on chain → score ≤ 10
2. **Tampered Certificate** - Altered marks → score ≥ 70 + heatmap
3. **Registry Mismatch** - Cert ID found but details don't match
4. **Duplicate Detection** - Same image/hash submitted multiple times
5. **API Tests** - POST /verify returns status 202, /status returns done

### Test Commands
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

## 🎬 Demo Script (3 minutes)

1. **Problem Introduction** (15s) - Show fake certificate problem
2. **Forged Certificate Demo** (45s) - Upload tampered cert → high risk score + heatmap
3. **Genuine Certificate Demo** (45s) - Upload anchored cert → low risk + blockchain proof
4. **Institution Workflow** (30s) - Bulk upload and anchor process
5. **Dashboard Analytics** (30s) - Fraud trends and duplicate detection

## 🔮 Future Roadmap

- **Mobile Apps** - iOS/Android verification apps
- **AI Enhancement** - Advanced deep learning models
- **Multi-chain Support** - Ethereum, Polygon, other EVM chains
- **Government Integration** - Direct API integration with government databases
- **Legal Pack Generator** - Automated complaint templates and evidence bundles

## 📞 Support & Contact

- **GitHub Issues** - For bug reports and feature requests
- **Documentation** - Comprehensive setup and API documentation
- **Demo Video** - 3-minute demonstration of key features

---

**VidyaPramanik** - Securing academic credentials with cutting-edge technology.
