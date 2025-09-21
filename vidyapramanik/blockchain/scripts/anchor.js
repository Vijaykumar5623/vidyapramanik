const hre = require("hardhat");

async function main() {
  // Get contract address from command line or use default
  const contractAddress = process.env.CONTRACT_ADDRESS || "0x0000000000000000000000000000000000000000";
  const certHash = process.argv[2];
  const reason = process.argv[3] || "Certificate verification";
  
  if (!certHash) {
    console.error("Usage: npx hardhat run scripts/anchor.js --network sepolia <certificate_hash> [reason]");
    process.exit(1);
  }
  
  console.log("Anchoring certificate hash:", certHash);
  console.log("Contract address:", contractAddress);
  
  // Get the contract instance
  const CertificateAnchor = await hre.ethers.getContractFactory("CertificateAnchor");
  const contract = CertificateAnchor.attach(contractAddress);
  
  // Get the signer
  const [signer] = await hre.ethers.getSigners();
  console.log("Signer:", signer.address);
  
  try {
    // Check if certificate is already anchored
    const isAnchored = await contract.isCertificateAnchored(certHash);
    console.log("Certificate already anchored:", isAnchored);
    
    if (isAnchored) {
      const latestRecord = await contract.getLatestCertificate(certHash);
      console.log("Latest anchor info:");
      console.log("- Anchorer:", latestRecord.anchorer);
      console.log("- Block:", latestRecord.blockNumber);
      console.log("- Timestamp:", new Date(latestRecord.timestamp * 1000).toISOString());
      console.log("- Reason:", latestRecord.reason);
      console.log("- Revoked:", latestRecord.revoked);
    }
    
    // Anchor the certificate
    console.log("\nAnchoring certificate...");
    const tx = await contract.anchorCertificate(certHash, reason);
    console.log("Transaction hash:", tx.hash);
    
    // Wait for confirmation
    console.log("Waiting for confirmation...");
    const receipt = await tx.wait();
    console.log("Confirmed in block:", receipt.blockNumber);
    console.log("Gas used:", receipt.gasUsed.toString());
    
    // Get the latest record
    const newRecord = await contract.getLatestCertificate(certHash);
    console.log("\nCertificate anchored successfully!");
    console.log("- Hash:", newRecord.hash);
    console.log("- Anchorer:", newRecord.anchorer);
    console.log("- Block:", newRecord.blockNumber);
    console.log("- Timestamp:", new Date(newRecord.timestamp * 1000).toISOString());
    console.log("- Reason:", newRecord.reason);
    
    // Generate Etherscan URL
    const explorerUrl = `https://sepolia.etherscan.io/tx/${tx.hash}`;
    console.log("\nView on Etherscan:", explorerUrl);
    
  } catch (error) {
    console.error("Anchoring failed:", error.message);
    
    if (error.message.includes("Only authorized institutions")) {
      console.log("\nNote: Only authorized institutions can anchor certificates.");
      console.log("Contact the contract owner to register your institution.");
    }
  }
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error("Script failed:", error);
    process.exit(1);
  });
