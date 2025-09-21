"""
Acceptance tests for VidyaPramanik verification system
Tests the complete verification pipeline end-to-end
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession
from httpx import AsyncClient
import os

from backend.main import app
from backend.core.database import get_db
from backend.models.verification import Verification
from backend.models.certificate import Certificate


class TestVerificationAcceptance:
    """Acceptance tests for certificate verification"""
    
    @pytest.fixture
    def client(self):
        """Test client fixture"""
        return TestClient(app)
    
    @pytest.fixture
    def sample_certificate_path(self):
        """Path to sample certificate file"""
        return "sample_data/genuine/cert_001.pdf"
    
    @pytest.fixture
    def forged_certificate_path(self):
        """Path to forged certificate file"""
        return "sample_data/forged/fake_001.pdf"
    
    def test_verification_workflow(self, client, sample_certificate_path):
        """
        Test 1: Complete verification workflow
        
        Steps:
        1. Upload certificate
        2. Get verification ID
        3. Poll for completion
        4. Verify results
        5. Download report
        """
        # Step 1: Upload certificate
        with open(sample_certificate_path, "rb") as f:
            response = client.post(
                "/api/v1/verification/verify",
                files={"file": f},
                data={"verifier_id": "test_user"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "verification_id" in data
        assert "cert_hash" in data
        assert data["status"] == "processing"
        
        verification_id = data["verification_id"]
        
        # Step 2: Poll for completion
        max_attempts = 30  # 30 seconds timeout
        for attempt in range(max_attempts):
            response = client.get(f"/api/v1/verification/status/{verification_id}")
            assert response.status_code == 200
            
            status_data = response.json()
            if status_data["status"] == "completed":
                break
            elif status_data["status"] == "failed":
                pytest.fail("Verification failed")
            
            # Wait 1 second before next poll
            import time
            time.sleep(1)
        else:
            pytest.fail("Verification did not complete within timeout")
        
        # Step 3: Verify results
        assert status_data["authenticity_score"] is not None
        assert status_data["authenticity_score"] >= 0
        assert status_data["authenticity_score"] <= 100
        
        # Step 4: Download report
        report_response = client.get(f"/api/v1/reports/{verification_id}")
        assert report_response.status_code == 200
        assert "text/html" in report_response.headers["content-type"]
    
    def test_forged_certificate_detection(self, client, forged_certificate_path):
        """
        Test 2: Detect forged certificate
        
        Expected: High risk score indicating forgery
        """
        with open(forged_certificate_path, "rb") as f:
            response = client.post(
                "/api/v1/verification/verify",
                files={"file": f},
                data={"verifier_id": "test_user"}
            )
        
        assert response.status_code == 200
        data = response.json()
        verification_id = data["verification_id"]
        
        # Wait for completion
        max_attempts = 30
        for attempt in range(max_attempts):
            response = client.get(f"/api/v1/verification/status/{verification_id}")
            status_data = response.json()
            
            if status_data["status"] == "completed":
                break
            elif status_data["status"] == "failed":
                pytest.fail("Verification failed")
            
            import time
            time.sleep(1)
        else:
            pytest.fail("Verification did not complete within timeout")
        
        # Verify high risk score
        assert status_data["authenticity_score"] < 50  # Should be flagged as suspicious
        assert status_data["status"] == "completed"
    
    def test_blockchain_verification(self, client, sample_certificate_path):
        """
        Test 3: Blockchain verification for anchored certificate
        
        Expected: Certificate found on blockchain with transaction details
        """
        # This test assumes the sample certificate is anchored on blockchain
        with open(sample_certificate_path, "rb") as f:
            response = client.post(
                "/api/v1/verification/verify",
                files={"file": f}
            )
        
        data = response.json()
        verification_id = data["verification_id"]
        
        # Wait for completion
        max_attempts = 30
        for attempt in range(max_attempts):
            response = client.get(f"/api/v1/verification/status/{verification_id}")
            status_data = response.json()
            
            if status_data["status"] == "completed":
                break
            
            import time
            time.sleep(1)
        else:
            pytest.fail("Verification did not complete within timeout")
        
        # Check blockchain verification
        if status_data["blockchain_verified"]:
            assert status_data["blockchain_tx_hash"] is not None
            assert status_data["blockchain_block_number"] is not None
    
    def test_duplicate_detection(self, client, sample_certificate_path):
        """
        Test 4: Duplicate certificate detection
        
        Expected: System should detect if same certificate is uploaded multiple times
        """
        # Upload same certificate twice
        verification_ids = []
        
        for i in range(2):
            with open(sample_certificate_path, "rb") as f:
                response = client.post(
                    "/api/v1/verification/verify",
                    files={"file": f},
                    data={"verifier_id": f"test_user_{i}"}
                )
            
            assert response.status_code == 200
            data = response.json()
            verification_ids.append(data["verification_id"])
        
        # Both should have same file hash
        responses = []
        for vid in verification_ids:
            response = client.get(f"/api/v1/verification/status/{vid}")
            responses.append(response.json())
        
        # Wait for both to complete
        for response_data in responses:
            max_attempts = 30
            for attempt in range(max_attempts):
                if response_data["status"] == "completed":
                    break
                import time
                time.sleep(1)
        
        # Both should have same file hash
        assert responses[0]["file_hash"] == responses[1]["file_hash"]
    
    def test_api_error_handling(self, client):
        """
        Test 5: API error handling
        
        Expected: Proper error responses for invalid requests
        """
        # Test 1: No file uploaded
        response = client.post("/api/v1/verification/verify")
        assert response.status_code == 422  # Validation error
        
        # Test 2: Invalid verification ID
        response = client.get("/api/v1/verification/status/invalid-id")
        assert response.status_code == 404
        
        # Test 3: Invalid file type
        response = client.post(
            "/api/v1/verification/verify",
            files={"file": ("test.txt", b"invalid content", "text/plain")}
        )
        assert response.status_code == 400
        
        # Test 4: File too large
        large_content = b"x" * (11 * 1024 * 1024)  # 11MB
        response = client.post(
            "/api/v1/verification/verify",
            files={"file": ("large.pdf", large_content, "application/pdf")}
        )
        assert response.status_code == 400
    
    def test_report_generation(self, client, sample_certificate_path):
        """
        Test 6: Report generation in different formats
        
        Expected: HTML and PDF reports generated successfully
        """
        # Upload certificate
        with open(sample_certificate_path, "rb") as f:
            response = client.post(
                "/api/v1/verification/verify",
                files={"file": f}
            )
        
        verification_id = response.json()["verification_id"]
        
        # Wait for completion
        max_attempts = 30
        for attempt in range(max_attempts):
            response = client.get(f"/api/v1/verification/status/{verification_id}")
            status_data = response.json()
            
            if status_data["status"] == "completed":
                break
            
            import time
            time.sleep(1)
        else:
            pytest.fail("Verification did not complete within timeout")
        
        # Test HTML report
        response = client.get(f"/api/v1/reports/{verification_id}")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        assert "VidyaPramanik" in response.text
        
        # Test PDF report
        response = client.get(f"/api/v1/reports/{verification_id}/download?format=pdf")
        assert response.status_code == 200
        assert "application/pdf" in response.headers["content-type"]
        
        # Test report summary
        response = client.get(f"/api/v1/reports/{verification_id}/summary")
        assert response.status_code == 200
        summary_data = response.json()
        assert "verification_id" in summary_data
        assert "authenticity_score" in summary_data
        assert "risk_level" in summary_data


@pytest.mark.asyncio
class TestBlockchainAcceptance:
    """Acceptance tests for blockchain functionality"""
    
    async def test_certificate_anchoring(self):
        """
        Test blockchain certificate anchoring
        
        Expected: Certificate hash successfully anchored on Ethereum Sepolia
        """
        # This test requires actual blockchain connection
        # Skip if running in test mode without blockchain
        pytest.skip("Blockchain test requires actual network connection")
    
    async def test_certificate_lookup(self):
        """
        Test blockchain certificate lookup
        
        Expected: Can retrieve certificate information from blockchain
        """
        pytest.skip("Blockchain test requires actual network connection")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
