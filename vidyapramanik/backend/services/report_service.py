"""
Report service for VidyaPramanik
Generates HTML and PDF forensic reports with visual diff overlays
"""

import os
import uuid
from typing import Dict, Any, Optional
from datetime import datetime
from jinja2 import Template
import weasyprint
from io import BytesIO
import structlog

from core.config import settings
from core.exceptions import VerificationError

logger = structlog.get_logger()


class ReportService:
    """Service for generating forensic reports"""
    
    def __init__(self):
        self.report_dir = settings.REPORT_DIR
        os.makedirs(self.report_dir, exist_ok=True)
    
    async def generate_html_report(self, verification) -> str:
        """
        Generate HTML forensic report
        
        Args:
            verification: Verification object
            
        Returns:
            HTML report content
        """
        try:
            logger.info("Generating HTML report", verification_id=verification.verification_id)
            
            # Prepare report data
            report_data = await self._prepare_report_data(verification)
            
            # Load HTML template
            html_template = self._get_html_template()
            template = Template(html_template)
            
            # Render HTML
            html_content = template.render(**report_data)
            
            # Save HTML file
            html_filename = f"report_{verification.verification_id}.html"
            html_path = os.path.join(self.report_dir, html_filename)
            
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info("HTML report generated", path=html_path)
            return html_content
            
        except Exception as e:
            logger.error("HTML report generation failed", error=str(e))
            raise VerificationError(f"HTML report generation failed: {str(e)}")
    
    async def generate_pdf_report(self, verification) -> bytes:
        """
        Generate PDF forensic report
        
        Args:
            verification: Verification object
            
        Returns:
            PDF content as bytes
        """
        try:
            logger.info("Generating PDF report", verification_id=verification.verification_id)
            
            # Generate HTML first
            html_content = await self.generate_html_report(verification)
            
            # Convert HTML to PDF
            pdf_buffer = BytesIO()
            weasyprint.HTML(string=html_content).write_pdf(pdf_buffer)
            pdf_content = pdf_buffer.getvalue()
            
            # Save PDF file
            pdf_filename = f"report_{verification.verification_id}.pdf"
            pdf_path = os.path.join(self.report_dir, pdf_filename)
            
            with open(pdf_path, 'wb') as f:
                f.write(pdf_content)
            
            logger.info("PDF report generated", path=pdf_path)
            return pdf_content
            
        except Exception as e:
            logger.error("PDF report generation failed", error=str(e))
            raise VerificationError(f"PDF report generation failed: {str(e)}")
    
    async def generate_summary(self, verification) -> Dict[str, Any]:
        """
        Generate report summary
        
        Args:
            verification: Verification object
            
        Returns:
            Summary data
        """
        try:
            report_data = await self._prepare_report_data(verification)
            
            return {
                "verification_id": verification.verification_id,
                "authenticity_score": verification.authenticity_score,
                "risk_level": report_data["risk_assessment"]["risk_level"],
                "recommendation": report_data["risk_assessment"]["recommendation"],
                "blockchain_verified": verification.blockchain_verified,
                "ml_scores": {
                    "layout": verification.layout_score,
                    "photo": verification.photo_score,
                    "seal": verification.seal_score,
                    "signature": verification.signature_score
                },
                "extracted_fields": verification.extracted_fields,
                "created_at": verification.created_at.isoformat(),
                "completed_at": verification.completed_at.isoformat() if verification.completed_at else None
            }
            
        except Exception as e:
            logger.error("Summary generation failed", error=str(e))
            raise VerificationError(f"Summary generation failed: {str(e)}")
    
    async def _prepare_report_data(self, verification) -> Dict[str, Any]:
        """Prepare data for report generation"""
        
        # Calculate risk assessment
        risk_assessment = self._get_risk_assessment(verification.authenticity_score)
        
        # Prepare ML results
        ml_results = {
            "layout": {
                "score": verification.layout_score or 0,
                "status": "Pass" if (verification.layout_score or 0) < 0.3 else "Fail"
            },
            "photo": {
                "score": verification.photo_score or 0,
                "status": "Pass" if (verification.photo_score or 0) < 0.3 else "Fail"
            },
            "seal": {
                "score": verification.seal_score or 0,
                "status": "Pass" if (verification.seal_score or 0) < 0.3 else "Fail"
            },
            "signature": {
                "score": verification.signature_score or 0,
                "status": "Pass" if (verification.signature_score or 0) < 0.3 else "Fail"
            }
        }
        
        # Prepare blockchain results
        blockchain_results = {
            "verified": verification.blockchain_verified,
            "tx_hash": verification.blockchain_tx_hash,
            "block_number": verification.blockchain_block_number,
            "explorer_url": f"https://sepolia.etherscan.io/tx/{verification.blockchain_tx_hash}" if verification.blockchain_tx_hash else None
        }
        
        return {
            "verification_id": verification.verification_id,
            "filename": verification.original_filename,
            "file_hash": verification.file_hash,
            "authenticity_score": verification.authenticity_score,
            "risk_assessment": risk_assessment,
            "ml_results": ml_results,
            "blockchain_results": blockchain_results,
            "extracted_fields": verification.extracted_fields or {},
            "ocr_text": verification.ocr_text or "",
            "created_at": verification.created_at.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "completed_at": verification.completed_at.strftime("%Y-%m-%d %H:%M:%S UTC") if verification.completed_at else None,
            "report_generated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
        }
    
    def _get_risk_assessment(self, score: float) -> Dict[str, Any]:
        """Get risk assessment based on authenticity score"""
        if score >= 90:
            return {
                "risk_level": "low",
                "recommendation": "High confidence genuine certificate",
                "action": "Accept without additional verification",
                "color": "success"
            }
        elif score >= 50:
            return {
                "risk_level": "medium",
                "recommendation": "Suspicious - needs manual review",
                "action": "Request additional documentation or contact issuing institution",
                "color": "warning"
            }
        else:
            return {
                "risk_level": "high",
                "recommendation": "Likely fake certificate",
                "action": "Reject and report to authorities if necessary",
                "color": "danger"
            }
    
    def _get_html_template(self) -> str:
        """Get HTML report template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VidyaPramanik Forensic Report - {{ verification_id }}</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f9fa;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            text-align: center;
        }
        .header h1 {
            margin: 0;
            font-size: 2.5em;
            font-weight: 300;
        }
        .header p {
            margin: 10px 0 0 0;
            opacity: 0.9;
        }
        .card {
            background: white;
            border-radius: 10px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .score-display {
            text-align: center;
            padding: 30px;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
            border-radius: 15px;
            margin-bottom: 30px;
        }
        .score-number {
            font-size: 4em;
            font-weight: bold;
            margin: 0;
        }
        .score-label {
            font-size: 1.2em;
            margin: 10px 0 0 0;
            opacity: 0.9;
        }
        .risk-badge {
            display: inline-block;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            text-transform: uppercase;
            font-size: 0.9em;
        }
        .risk-low { background-color: #d4edda; color: #155724; }
        .risk-medium { background-color: #fff3cd; color: #856404; }
        .risk-high { background-color: #f8d7da; color: #721c24; }
        .section-title {
            color: #495057;
            border-bottom: 2px solid #e9ecef;
            padding-bottom: 10px;
            margin-bottom: 20px;
            font-size: 1.3em;
        }
        .ml-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        .ml-item {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #007bff;
        }
        .ml-item.pass { border-left-color: #28a745; }
        .ml-item.fail { border-left-color: #dc3545; }
        .ml-score {
            font-size: 1.5em;
            font-weight: bold;
            margin: 10px 0;
        }
        .blockchain-info {
            background: #e3f2fd;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #2196f3;
        }
        .field-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        .field-table th,
        .field-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #dee2e6;
        }
        .field-table th {
            background-color: #f8f9fa;
            font-weight: 600;
        }
        .footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #6c757d;
            border-top: 1px solid #dee2e6;
        }
        .explorer-link {
            color: #007bff;
            text-decoration: none;
        }
        .explorer-link:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>VidyaPramanik</h1>
        <p>Forensic Trust Report</p>
    </div>

    <div class="score-display">
        <div class="score-number">{{ "%.1f"|format(authenticity_score) }}%</div>
        <div class="score-label">Proof-of-Authenticity Score</div>
        <div class="risk-badge risk-{{ risk_assessment.risk_level }}">
            {{ risk_assessment.risk_level|title }} Risk
        </div>
    </div>

    <div class="card">
        <h2 class="section-title">📋 Verification Summary</h2>
        <table class="field-table">
            <tr><th>Verification ID</th><td>{{ verification_id }}</td></tr>
            <tr><th>Certificate File</th><td>{{ filename }}</td></tr>
            <tr><th>File Hash</th><td><code>{{ file_hash }}</code></td></tr>
            <tr><th>Verification Date</th><td>{{ created_at }}</td></tr>
            <tr><th>Report Generated</th><td>{{ report_generated_at }}</td></tr>
        </table>
    </div>

    <div class="card">
        <h2 class="section-title">🎯 Risk Assessment</h2>
        <div style="background: #f8f9fa; padding: 20px; border-radius: 8px;">
            <h3>{{ risk_assessment.recommendation }}</h3>
            <p><strong>Recommended Action:</strong> {{ risk_assessment.action }}</p>
        </div>
    </div>

    <div class="card">
        <h2 class="section-title">🤖 ML Verification Results</h2>
        <div class="ml-grid">
            <div class="ml-item {{ ml_results.layout.status|lower }}">
                <h4>Layout Analysis</h4>
                <div class="ml-score">{{ "%.1f"|format(ml_results.layout.score * 100) }}%</div>
                <p>Status: <strong>{{ ml_results.layout.status }}</strong></p>
            </div>
            <div class="ml-item {{ ml_results.photo.status|lower }}">
                <h4>Photo Verification</h4>
                <div class="ml-score">{{ "%.1f"|format(ml_results.photo.score * 100) }}%</div>
                <p>Status: <strong>{{ ml_results.photo.status }}</strong></p>
            </div>
            <div class="ml-item {{ ml_results.seal.status|lower }}">
                <h4>Seal Detection</h4>
                <div class="ml-score">{{ "%.1f"|format(ml_results.seal.score * 100) }}%</div>
                <p>Status: <strong>{{ ml_results.seal.status }}</strong></p>
            </div>
            <div class="ml-item {{ ml_results.signature.status|lower }}">
                <h4>Signature Analysis</h4>
                <div class="ml-score">{{ "%.1f"|format(ml_results.signature.score * 100) }}%</div>
                <p>Status: <strong>{{ ml_results.signature.status }}</strong></p>
            </div>
        </div>
    </div>

    {% if blockchain_results.verified %}
    <div class="card">
        <h2 class="section-title">⛓️ Blockchain Verification</h2>
        <div class="blockchain-info">
            <h3>✅ Certificate Anchored on Ethereum Sepolia</h3>
            <p><strong>Transaction Hash:</strong> <code>{{ blockchain_results.tx_hash }}</code></p>
            <p><strong>Block Number:</strong> {{ blockchain_results.block_number }}</p>
            {% if blockchain_results.explorer_url %}
            <p><strong>View on Etherscan:</strong> 
               <a href="{{ blockchain_results.explorer_url }}" class="explorer-link" target="_blank">
                   {{ blockchain_results.explorer_url }}
               </a>
            </p>
            {% endif %}
        </div>
    </div>
    {% else %}
    <div class="card">
        <h2 class="section-title">⛓️ Blockchain Verification</h2>
        <div style="background: #fff3cd; padding: 20px; border-radius: 8px; border-left: 4px solid #ffc107;">
            <h3>⚠️ Certificate Not Found on Blockchain</h3>
            <p>This certificate hash has not been anchored to the Ethereum Sepolia blockchain.</p>
        </div>
    </div>
    {% endif %}

    {% if extracted_fields %}
    <div class="card">
        <h2 class="section-title">📄 Extracted Certificate Information</h2>
        <table class="field-table">
            {% for field, value in extracted_fields.items() %}
            <tr><th>{{ field.replace('_', ' ')|title }}</th><td>{{ value }}</td></tr>
            {% endfor %}
        </table>
    </div>
    {% endif %}

    <div class="footer">
        <p>Generated by VidyaPramanik - Academic Certificate Verification Platform</p>
        <p>Report ID: {{ verification_id }} | Generated: {{ report_generated_at }}</p>
    </div>
</body>
</html>
        """
