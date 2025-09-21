// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";

/**
 * @title CertificateAnchor
 * @dev Smart contract for anchoring certificate hashes on Ethereum Sepolia
 * @author VidyaPramanik Team
 */
contract CertificateAnchor is Ownable, ReentrancyGuard {
    
    // Events
    event CertificateAnchored(
        bytes32 indexed certHash,
        address indexed anchorer,
        uint256 blockNumber,
        uint256 timestamp,
        string reason
    );
    
    event InstitutionRegistered(
        address indexed institution,
        string name,
        uint256 timestamp
    );
    
    // Structs
    struct CertificateRecord {
        bytes32 hash;
        address anchorer;
        uint256 blockNumber;
        uint256 timestamp;
        string reason;
        bool revoked;
    }
    
    struct Institution {
        string name;
        bool isVerified;
        uint256 registrationTime;
    }
    
    // State variables
    mapping(bytes32 => CertificateRecord[]) public certificates;
    mapping(address => Institution) public institutions;
    mapping(address => bool) public authorizedInstitutions;
    
    uint256 public totalAnchors;
    uint256 public totalInstitutions;
    
    // Modifiers
    modifier onlyAuthorizedInstitution() {
        require(
            authorizedInstitutions[msg.sender] || msg.sender == owner(),
            "Only authorized institutions can anchor certificates"
        );
        _;
    }
    
    modifier validHash(bytes32 _hash) {
        require(_hash != bytes32(0), "Invalid certificate hash");
        _;
    }
    
    // Constructor
    constructor() Ownable() {
        // Register the contract owner as an authorized institution
        authorizedInstitutions[msg.sender] = true;
        institutions[msg.sender] = Institution({
            name: "VidyaPramanik Platform",
            isVerified: true,
            registrationTime: block.timestamp
        });
        totalInstitutions = 1;
    }
    
    /**
     * @dev Anchor a certificate hash to the blockchain
     * @param _certHash SHA-256 hash of the certificate
     * @param _reason Reason for anchoring (optional)
     */
    function anchorCertificate(
        bytes32 _certHash,
        string memory _reason
    ) 
        external 
        onlyAuthorizedInstitution 
        validHash(_certHash)
        nonReentrant
    {
        CertificateRecord memory newRecord = CertificateRecord({
            hash: _certHash,
            anchorer: msg.sender,
            blockNumber: block.number,
            timestamp: block.timestamp,
            reason: _reason,
            revoked: false
        });
        
        certificates[_certHash].push(newRecord);
        totalAnchors++;
        
        emit CertificateAnchored(
            _certHash,
            msg.sender,
            block.number,
            block.timestamp,
            _reason
        );
    }
    
    /**
     * @dev Get the latest certificate record for a hash
     * @param _certHash Certificate hash to lookup
     * @return Latest certificate record
     */
    function getLatestCertificate(bytes32 _certHash) 
        external 
        view 
        returns (CertificateRecord memory) 
    {
        require(certificates[_certHash].length > 0, "Certificate not found");
        return certificates[_certHash][certificates[_certHash].length - 1];
    }
    
    /**
     * @dev Get all certificate records for a hash
     * @param _certHash Certificate hash to lookup
     * @return Array of certificate records
     */
    function getCertificateHistory(bytes32 _certHash) 
        external 
        view 
        returns (CertificateRecord[] memory) 
    {
        return certificates[_certHash];
    }
    
    /**
     * @dev Check if a certificate is anchored
     * @param _certHash Certificate hash to check
     * @return True if certificate is anchored
     */
    function isCertificateAnchored(bytes32 _certHash) 
        external 
        view 
        returns (bool) 
    {
        return certificates[_certHash].length > 0;
    }
    
    /**
     * @dev Get certificate count for a hash
     * @param _certHash Certificate hash
     * @return Number of times certificate has been anchored
     */
    function getCertificateCount(bytes32 _certHash) 
        external 
        view 
        returns (uint256) 
    {
        return certificates[_certHash].length;
    }
    
    /**
     * @dev Register a new institution
     * @param _institution Address of the institution
     * @param _name Name of the institution
     */
    function registerInstitution(
        address _institution,
        string memory _name
    ) external onlyOwner {
        require(_institution != address(0), "Invalid institution address");
        require(!authorizedInstitutions[_institution], "Institution already registered");
        
        authorizedInstitutions[_institution] = true;
        institutions[_institution] = Institution({
            name: _name,
            isVerified: true,
            registrationTime: block.timestamp
        });
        totalInstitutions++;
        
        emit InstitutionRegistered(_institution, _name, block.timestamp);
    }
    
    /**
     * @dev Revoke institution authorization
     * @param _institution Address of the institution to revoke
     */
    function revokeInstitution(address _institution) external onlyOwner {
        require(authorizedInstitutions[_institution], "Institution not registered");
        authorizedInstitutions[_institution] = false;
        institutions[_institution].isVerified = false;
    }
    
    /**
     * @dev Revoke a certificate anchor
     * @param _certHash Certificate hash to revoke
     * @param _index Index of the anchor to revoke
     */
    function revokeCertificateAnchor(
        bytes32 _certHash,
        uint256 _index
    ) external onlyAuthorizedInstitution {
        require(_index < certificates[_certHash].length, "Invalid anchor index");
        require(
            certificates[_certHash][_index].anchorer == msg.sender || msg.sender == owner(),
            "Only anchorer or owner can revoke"
        );
        
        certificates[_certHash][_index].revoked = true;
    }
    
    /**
     * @dev Get contract statistics
     * @return Total anchors and institutions
     */
    function getStats() external view returns (uint256, uint256) {
        return (totalAnchors, totalInstitutions);
    }
    
    /**
     * @dev Emergency function to pause contract (only owner)
     */
    function emergencyPause() external onlyOwner {
        // Implementation would depend on OpenZeppelin's Pausable if needed
        // For now, this is a placeholder
    }
}
