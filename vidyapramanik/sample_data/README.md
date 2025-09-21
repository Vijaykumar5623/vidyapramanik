# Sample Data for VidyaPramanik

This directory contains sample certificates for testing and demonstration purposes.

## Directory Structure

```
sample_data/
├── genuine/           # Authentic certificates
│   ├── cert_001.pdf  # Sample genuine certificate 1
│   ├── cert_002.jpg  # Sample genuine certificate 2
│   └── cert_003.png  # Sample genuine certificate 3
├── forged/           # Tampered/fake certificates
│   ├── fake_001.pdf  # Sample forged certificate 1
│   ├── fake_002.jpg  # Sample forged certificate 2
│   └── fake_003.png  # Sample forged certificate 3
└── templates/        # Certificate templates
    ├── university_template.pdf
    └── college_template.pdf
```

## Sample Certificates

### Genuine Certificates
- **cert_001.pdf**: University degree certificate (anchored on blockchain)
- **cert_002.jpg**: College diploma certificate
- **cert_003.png**: Professional certification

### Forged Certificates
- **fake_001.pdf**: Certificate with altered grades/marks
- **fake_002.jpg**: Certificate with replaced photo
- **fake_003.png**: Certificate with forged signature

## Usage

1. **Testing Verification**: Use these samples to test the verification pipeline
2. **Demo Purposes**: Show the platform's capabilities with real-looking certificates
3. **ML Training**: Use for training and fine-tuning ML models
4. **Acceptance Tests**: Validate the system against known good and bad samples

## Generating Sample Data

To generate additional sample certificates:

```bash
# Generate synthetic certificates
python scripts/generate_samples.py --type genuine --count 10
python scripts/generate_samples.py --type forged --count 5

# Create tampered versions
python scripts/tamper_certificates.py --input genuine/ --output forged/
```

## Security Notice

⚠️ **Important**: These are sample certificates for testing only. Do not use them for any real verification purposes. The forged certificates are created specifically for testing the platform's detection capabilities.

## File Formats

Supported formats:
- PDF (recommended for full certificates)
- PNG (high quality images)
- JPEG (standard photos)
- WEBP (modern web format)

## Metadata

Each sample certificate includes:
- Certificate ID
- Student name
- Course/program
- Issue date
- Institution information
- Grade/marks
- Digital signature (simulated)
- University seal (simulated)
