"""
Blockchain service for VidyaPramanik
Handles Ethereum Sepolia blockchain interactions
"""

import asyncio
from typing import Dict, Any, Optional
from web3 import Web3
from eth_account import Account
import structlog

from core.config import settings
from core.exceptions import BlockchainError

logger = structlog.get_logger()


class BlockchainService:
    """Service for blockchain operations"""
    
    def __init__(self, db=None):
        self.db = db
        self.w3 = Web3(Web3.HTTPProvider(settings.RPC_URL))
        self.account = Account.from_key(settings.PRIVATE_KEY)
        self.contract_address = settings.ANCHOR_CONTRACT_ADDRESS
        self.chain_id = settings.CHAIN_ID
        
        # Contract ABI (simplified)
        self.contract_abi = [
            {
                "inputs": [
                    {"internalType": "bytes32", "name": "_certHash", "type": "bytes32"},
                    {"internalType": "string", "name": "_reason", "type": "string"}
                ],
                "name": "anchorCertificate",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "bytes32", "name": "_certHash", "type": "bytes32"}],
                "name": "isCertificateAnchored",
                "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "bytes32", "name": "_certHash", "type": "bytes32"}],
                "name": "getLatestCertificate",
                "outputs": [
                    {"internalType": "bytes32", "name": "hash", "type": "bytes32"},
                    {"internalType": "address", "name": "anchorer", "type": "address"},
                    {"internalType": "uint256", "name": "blockNumber", "type": "uint256"},
                    {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
                    {"internalType": "string", "name": "reason", "type": "string"},
                    {"internalType": "bool", "name": "revoked", "type": "bool"}
                ],
                "stateMutability": "view",
                "type": "function"
            }
        ]
        
        # Initialize contract
        if self.contract_address != "0x0000000000000000000000000000000000000000":
            self.contract = self.w3.eth.contract(
                address=self.contract_address,
                abi=self.contract_abi
            )
        else:
            self.contract = None
            logger.warning("Contract address not set - blockchain operations disabled")
    
    async def verify_hash(self, cert_hash: str) -> Dict[str, Any]:
        """
        Verify certificate hash on blockchain
        
        Args:
            cert_hash: SHA-256 hash of the certificate
            
        Returns:
            Blockchain verification results
        """
        try:
            logger.info("Verifying certificate hash on blockchain", cert_hash=cert_hash)
            
            if not self.contract:
                # Return simulated result for development
                return {
                    "is_anchored": False,
                    "tx_hash": None,
                    "block_number": None,
                    "anchorer": None,
                    "timestamp": None,
                    "reason": "Contract not deployed"
                }
            
            # Convert hash to bytes32
            hash_bytes = Web3.to_bytes(hexstr=cert_hash)
            
            # Check if certificate is anchored
            is_anchored = self.contract.functions.isCertificateAnchored(hash_bytes).call()
            
            result = {
                "is_anchored": is_anchored,
                "tx_hash": None,
                "block_number": None,
                "anchorer": None,
                "timestamp": None,
                "reason": None
            }
            
            if is_anchored:
                # Get latest certificate record
                cert_record = self.contract.functions.getLatestCertificate(hash_bytes).call()
                
                result.update({
                    "tx_hash": cert_record[2],  # This would need to be tracked separately
                    "block_number": cert_record[2],
                    "anchorer": cert_record[1],
                    "timestamp": cert_record[3],
                    "reason": cert_record[4]
                })
            
            logger.info("Blockchain verification completed", 
                       is_anchored=is_anchored)
            
            return result
            
        except Exception as e:
            logger.error("Blockchain verification failed", error=str(e))
            raise BlockchainError(f"Blockchain verification failed: {str(e)}")
    
    async def anchor_certificate(
        self,
        cert_hash: str,
        institution_id: str,
        reason: str = "Certificate verification"
    ) -> Dict[str, Any]:
        """
        Anchor certificate hash to blockchain
        
        Args:
            cert_hash: SHA-256 hash of the certificate
            institution_id: Institution ID anchoring the certificate
            reason: Reason for anchoring
            
        Returns:
            Transaction details
        """
        try:
            logger.info("Anchoring certificate to blockchain", 
                       cert_hash=cert_hash, institution_id=institution_id)
            
            if not self.contract:
                raise BlockchainError("Contract not deployed")
            
            # Convert hash to bytes32
            hash_bytes = Web3.to_bytes(hexstr=cert_hash)
            
            # Build transaction
            transaction = self.contract.functions.anchorCertificate(
                hash_bytes, reason
            ).build_transaction({
                'from': self.account.address,
                'gas': 200000,
                'gasPrice': self.w3.eth.gas_price,
                'nonce': self.w3.eth.get_transaction_count(self.account.address),
                'chainId': self.chain_id
            })
            
            # Sign transaction
            signed_txn = self.w3.eth.account.sign_transaction(transaction, settings.PRIVATE_KEY)
            
            # Send transaction
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            # Wait for confirmation
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            result = {
                "tx_hash": tx_hash.hex(),
                "block_number": receipt.blockNumber,
                "gas_used": receipt.gasUsed,
                "status": "confirmed" if receipt.status == 1 else "failed"
            }
            
            # Save to database if available
            if self.db:
                await self._save_anchor_record(
                    cert_hash=cert_hash,
                    institution_id=institution_id,
                    tx_hash=tx_hash.hex(),
                    block_number=receipt.blockNumber,
                    gas_used=receipt.gasUsed
                )
            
            logger.info("Certificate anchored successfully", 
                       tx_hash=tx_hash.hex(), block_number=receipt.blockNumber)
            
            return result
            
        except Exception as e:
            logger.error("Certificate anchoring failed", error=str(e))
            raise BlockchainError(f"Certificate anchoring failed: {str(e)}")
    
    async def lookup_certificate(self, cert_hash: str) -> Optional[Dict[str, Any]]:
        """
        Lookup certificate on blockchain
        
        Args:
            cert_hash: SHA-256 hash of the certificate
            
        Returns:
            Certificate record or None
        """
        try:
            if not self.contract:
                return None
            
            # Convert hash to bytes32
            hash_bytes = Web3.to_bytes(hexstr=cert_hash)
            
            # Check if certificate is anchored
            is_anchored = self.contract.functions.isCertificateAnchored(hash_bytes).call()
            
            if not is_anchored:
                return None
            
            # Get latest certificate record
            cert_record = self.contract.functions.getLatestCertificate(hash_bytes).call()
            
            return {
                "hash": cert_record[0].hex(),
                "anchorer": cert_record[1],
                "block_number": cert_record[2],
                "timestamp": cert_record[3],
                "reason": cert_record[4],
                "revoked": cert_record[5]
            }
            
        except Exception as e:
            logger.error("Certificate lookup failed", error=str(e))
            return None
    
    async def get_transaction_status(self, tx_hash: str) -> Optional[Dict[str, Any]]:
        """
        Get transaction status and confirmations
        
        Args:
            tx_hash: Transaction hash
            
        Returns:
            Transaction status information
        """
        try:
            # Get transaction receipt
            receipt = self.w3.eth.get_transaction_receipt(tx_hash)
            
            # Get current block number
            current_block = self.w3.eth.block_number
            
            # Calculate confirmations
            confirmations = current_block - receipt.blockNumber + 1
            
            return {
                "tx_hash": tx_hash,
                "status": "confirmed" if receipt.status == 1 else "failed",
                "confirmations": confirmations,
                "block_number": receipt.blockNumber,
                "gas_used": receipt.gasUsed
            }
            
        except Exception as e:
            logger.error("Transaction status check failed", error=str(e))
            return None
    
    async def _save_anchor_record(
        self,
        cert_hash: str,
        institution_id: str,
        tx_hash: str,
        block_number: int,
        gas_used: int
    ):
        """Save anchor record to database"""
        try:
            from models.blockchain_anchor import BlockchainAnchor
            
            anchor_record = BlockchainAnchor(
                cert_hash=cert_hash,
                tx_hash=tx_hash,
                block_number=block_number,
                gas_used=gas_used,
                anchorer_address=self.account.address,
                institution_id=institution_id,
                status="confirmed"
            )
            
            self.db.add(anchor_record)
            await self.db.commit()
            
            logger.info("Anchor record saved to database", tx_hash=tx_hash)
            
        except Exception as e:
            logger.error("Failed to save anchor record", error=str(e))
            # Don't raise exception as blockchain operation succeeded
