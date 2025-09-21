-- VidyaPramanik Database Initialization Script
-- PostgreSQL database setup for certificate verification platform

-- Create database (run as superuser)
-- CREATE DATABASE vidyapramanik;

-- Connect to database
-- \c vidyapramanik;

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create institutions table
CREATE TABLE IF NOT EXISTS institutions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    institution_code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(20),
    address TEXT,
    type VARCHAR(50),
    accreditation VARCHAR(100),
    wallet_address VARCHAR(42),
    is_verified BOOLEAN DEFAULT FALSE,
    api_key VARCHAR(64) UNIQUE,
    is_active BOOLEAN DEFAULT TRUE,
    total_certificates INTEGER DEFAULT 0,
    verified_certificates INTEGER DEFAULT 0,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create certificates table
CREATE TABLE IF NOT EXISTS certificates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cert_id VARCHAR(100) UNIQUE NOT NULL,
    cert_hash VARCHAR(64) NOT NULL,
    student_name VARCHAR(255) NOT NULL,
    roll_number VARCHAR(50),
    course VARCHAR(255) NOT NULL,
    institution_id UUID NOT NULL REFERENCES institutions(id),
    institution_name VARCHAR(255) NOT NULL,
    issue_date TIMESTAMP WITH TIME ZONE NOT NULL,
    grade VARCHAR(10),
    marks VARCHAR(20),
    metadata JSONB,
    is_active BOOLEAN DEFAULT TRUE,
    is_anchored BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create verifications table
CREATE TABLE IF NOT EXISTS verifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    verification_id VARCHAR(36) UNIQUE NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_hash VARCHAR(64) NOT NULL,
    file_size INTEGER NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'processing',
    authenticity_score FLOAT,
    ml_results JSONB,
    layout_score FLOAT,
    photo_score FLOAT,
    seal_score FLOAT,
    signature_score FLOAT,
    blockchain_verified BOOLEAN DEFAULT FALSE,
    blockchain_tx_hash VARCHAR(66),
    blockchain_block_number INTEGER,
    ocr_text TEXT,
    extracted_fields JSONB,
    report_url VARCHAR(500),
    report_generated_at TIMESTAMP WITH TIME ZONE,
    verifier_id VARCHAR(100),
    institution_hint VARCHAR(100),
    certificate_id UUID REFERENCES certificates(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE
);

-- Create blockchain_anchors table
CREATE TABLE IF NOT EXISTS blockchain_anchors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    certificate_id UUID NOT NULL REFERENCES certificates(id),
    cert_hash VARCHAR(64) NOT NULL,
    tx_hash VARCHAR(66) UNIQUE NOT NULL,
    block_number INTEGER NOT NULL,
    gas_used INTEGER,
    gas_price VARCHAR(20),
    anchorer_address VARCHAR(42) NOT NULL,
    institution_id UUID REFERENCES institutions(id),
    status VARCHAR(20) DEFAULT 'pending',
    confirmation_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    confirmed_at TIMESTAMP WITH TIME ZONE
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_institutions_code ON institutions(institution_code);
CREATE INDEX IF NOT EXISTS idx_institutions_api_key ON institutions(api_key);
CREATE INDEX IF NOT EXISTS idx_certificates_hash ON certificates(cert_hash);
CREATE INDEX IF NOT EXISTS idx_certificates_institution ON certificates(institution_id);
CREATE INDEX IF NOT EXISTS idx_verifications_id ON verifications(verification_id);
CREATE INDEX IF NOT EXISTS idx_verifications_hash ON verifications(file_hash);
CREATE INDEX IF NOT EXISTS idx_verifications_status ON verifications(status);
CREATE INDEX IF NOT EXISTS idx_blockchain_anchors_hash ON blockchain_anchors(cert_hash);
CREATE INDEX IF NOT EXISTS idx_blockchain_anchors_tx ON blockchain_anchors(tx_hash);

-- Insert sample institution
INSERT INTO institutions (
    institution_code, 
    name, 
    email, 
    type, 
    is_verified, 
    is_active
) VALUES (
    'DEMO001',
    'Demo University',
    'admin@demouniversity.edu',
    'university',
    TRUE,
    TRUE
) ON CONFLICT (institution_code) DO NOTHING;

-- Insert sample certificates
INSERT INTO certificates (
    cert_id,
    cert_hash,
    student_name,
    roll_number,
    course,
    institution_id,
    institution_name,
    issue_date,
    grade,
    marks
) VALUES 
(
    'CERT-2024-001',
    'a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456',
    'John Doe',
    '2024001',
    'Bachelor of Technology in Computer Science',
    (SELECT id FROM institutions WHERE institution_code = 'DEMO001'),
    'Demo University',
    '2024-01-15',
    'A+',
    '95%'
),
(
    'CERT-2024-002',
    'b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef1234567',
    'Jane Smith',
    '2024002',
    'Master of Science in Engineering',
    (SELECT id FROM institutions WHERE institution_code = 'DEMO001'),
    'Demo University',
    '2024-01-14',
    'A',
    '92%'
) ON CONFLICT (cert_id) DO NOTHING;

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_institutions_updated_at BEFORE UPDATE ON institutions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_certificates_updated_at BEFORE UPDATE ON certificates
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_verifications_updated_at BEFORE UPDATE ON verifications
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create function to update institution certificate counts
CREATE OR REPLACE FUNCTION update_institution_certificate_count()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE institutions 
        SET total_certificates = total_certificates + 1
        WHERE id = NEW.institution_id;
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        UPDATE institutions 
        SET total_certificates = total_certificates - 1
        WHERE id = OLD.institution_id;
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ language 'plpgsql';

-- Create trigger for certificate count updates
CREATE TRIGGER update_institution_certificate_count_trigger
    AFTER INSERT OR DELETE ON certificates
    FOR EACH ROW EXECUTE FUNCTION update_institution_certificate_count();

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO vidyapramanik_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO vidyapramanik_user;

-- Create views for common queries
CREATE OR REPLACE VIEW verification_summary AS
SELECT 
    v.verification_id,
    v.original_filename,
    v.status,
    v.authenticity_score,
    v.blockchain_verified,
    v.created_at,
    v.completed_at,
    i.name as institution_name,
    c.student_name,
    c.course
FROM verifications v
LEFT JOIN certificates c ON v.certificate_id = c.id
LEFT JOIN institutions i ON c.institution_id = i.id;

CREATE OR REPLACE VIEW institution_stats AS
SELECT 
    i.id,
    i.name,
    i.institution_code,
    i.total_certificates,
    i.verified_certificates,
    COUNT(c.id) as actual_certificates,
    COUNT(ba.id) as anchored_certificates,
    ROUND(COUNT(ba.id)::numeric / NULLIF(COUNT(c.id), 0) * 100, 2) as anchoring_rate
FROM institutions i
LEFT JOIN certificates c ON i.id = c.institution_id
LEFT JOIN blockchain_anchors ba ON c.id = ba.certificate_id
GROUP BY i.id, i.name, i.institution_code, i.total_certificates, i.verified_certificates;

-- Insert sample verification record
INSERT INTO verifications (
    verification_id,
    original_filename,
    file_hash,
    file_size,
    file_type,
    status,
    authenticity_score,
    layout_score,
    photo_score,
    seal_score,
    signature_score,
    blockchain_verified,
    extracted_fields,
    certificate_id
) VALUES (
    'demo-verification-001',
    'sample_certificate.pdf',
    'a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456',
    1024000,
    'application/pdf',
    'completed',
    95.5,
    0.05,
    0.02,
    0.08,
    0.03,
    TRUE,
    '{"student_name": "John Doe", "course": "Bachelor of Technology in Computer Science", "grade": "A+"}',
    (SELECT id FROM certificates WHERE cert_id = 'CERT-2024-001')
) ON CONFLICT (verification_id) DO NOTHING;

-- Display completion message
DO $$
BEGIN
    RAISE NOTICE 'VidyaPramanik database initialization completed successfully!';
    RAISE NOTICE 'Sample data inserted:';
    RAISE NOTICE '- 1 institution (Demo University)';
    RAISE NOTICE '- 2 certificates';
    RAISE NOTICE '- 1 verification record';
END $$;
