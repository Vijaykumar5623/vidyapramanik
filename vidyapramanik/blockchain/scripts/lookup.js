const hre = require("hardhat");

async function main() {
  // Get contract address from command line or use default
  const contractAddress = process.env.CONTRACT_ADDRESS || "0x0000000000000000000000000000000000000000";
  const certHash = process.argv[2];
  
  if (!certHash) {
    console.error("Usage: npx hardhat run scripts/lookup.js --network sepolia <certificate_hash>");
    process.exit(1);
  }
  
  console.log("Looking up certificate hash:", certHash);
  console.log("Contract address:", contractAddress);
  
  // Get the contract instance
  const CertificateAnchor = await hre.ethers.getContractFactory("CertificateAnchor");
  const contract = CertificateAnchor.attach(contractAddress);
  
  try {
    // Check if certificate is anchored
    const isAnchored = await contract.isCertificateAnchored(certHash);
    console.log("Certificate anchored:", isAnchored);
    
    if (!isAnchored) {
      console.log("Certificate not found on blockchain.");
      return;
    }
    
    // Get certificate count
    const count = await contract.getCertificateCount(certHash);
    console.log("Number of anchors:", count.toString());
    
    // Get latest certificate record
    const latestRecord = await contract.getLatestCertificate(certHash);
    console.log("\nLatest Anchor Information:");
    console.log("==========================");
    console.log("Hash:", latestRecord.hash);
    console.log("Anchorer:", latestRecord.anchorer);
    console.log("Block Number:", latestRecord.blockNumber);
    console.log("Timestamp:", new Date(latestRecord.timestamp * 1000).toISOString());
    console.log("Reason:", latestRecord.reason);
    console.log("Revoked:", latestRecord.revoked);
    
    // Get institution info if available
    try {
      const institution = await contract.institutions(latestRecord.anchorer);
      if (institution.name !== "") {
        console.log("\nInstitution Information:");
        console.log("========================");
        console.log("Name:", institution.name);
        console.log("Verified:", institution.isVerified);
        console.log("Registration Time:", new Date(institution.registrationTime * 1000).toISOString());
      }
    } catch (error) {
      console.log("Institution info not available");
    }
    
    // Get full history if multiple anchors
    if (count > 1) {
      console.log("\nFull Anchor History:");
      console.log("===================");
      const history = await contract.getCertificateHistory(certHash);
      
      history.forEach((record, index) => {
        console.log(`\nAnchor ${index + 1}:`);
        console.log("- Hash:", record.hash);
        console.log("- Anchorer:", record.anchorer);
        console.log("- Block:", record.blockNumber);
        console.log("- Timestamp:", new Date(record.timestamp * 1000).toISOString());
        console.log("- Reason:", record.reason);
        console.log("- Revoked:", record.revoked);
      });
    }
    
    // Generate Etherscan URL for the latest transaction
    console.log("\nBlockchain Explorer:");
    console.log("===================");
    console.log("Contract:", `https://sepolia.etherscan.io/address/${contractAddress}`);
    console.log("Block:", `https://sepolia.etherscan.io/block/${latestRecord.blockNumber}`);
    
  } catch (error) {
    console.error("Lookup failed:", error.message);
  }
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error("Script failed:", error);
    process.exit(1);
  });
