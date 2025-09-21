const hre = require("hardhat");

async function main() {
  console.log("Deploying CertificateAnchor contract to Ethereum Sepolia...");
  
  // Get the contract factory
  const CertificateAnchor = await hre.ethers.getContractFactory("CertificateAnchor");
  
  // Deploy the contract
  const certificateAnchor = await CertificateAnchor.deploy();
  
  // Wait for deployment to complete
  await certificateAnchor.deployed();
  
  console.log("CertificateAnchor deployed to:", certificateAnchor.address);
  console.log("Transaction hash:", certificateAnchor.deployTransaction.hash);
  
  // Verify the contract on Etherscan (optional)
  if (hre.network.name === "sepolia") {
    console.log("Waiting for block confirmations...");
    await certificateAnchor.deployTransaction.wait(6);
    
    try {
      await hre.run("verify:verify", {
        address: certificateAnchor.address,
        constructorArguments: [],
      });
      console.log("Contract verified on Etherscan!");
    } catch (error) {
      console.log("Verification failed:", error.message);
    }
  }
  
  // Save deployment info
  const deploymentInfo = {
    network: hre.network.name,
    contractAddress: certificateAnchor.address,
    transactionHash: certificateAnchor.deployTransaction.hash,
    blockNumber: certificateAnchor.deployTransaction.blockNumber,
    timestamp: new Date().toISOString(),
    deployer: certificateAnchor.deployTransaction.from
  };
  
  console.log("\nDeployment Summary:");
  console.log("==================");
  console.log("Network:", deploymentInfo.network);
  console.log("Contract Address:", deploymentInfo.contractAddress);
  console.log("Transaction Hash:", deploymentInfo.transactionHash);
  console.log("Block Number:", deploymentInfo.blockNumber);
  console.log("Deployer:", deploymentInfo.deployer);
  console.log("Timestamp:", deploymentInfo.timestamp);
  
  // Save to file for reference
  const fs = require('fs');
  const deploymentsDir = './deployments';
  if (!fs.existsSync(deploymentsDir)) {
    fs.mkdirSync(deploymentsDir);
  }
  
  const filename = `${deploymentsDir}/${hre.network.name}-${Date.now()}.json`;
  fs.writeFileSync(filename, JSON.stringify(deploymentInfo, null, 2));
  console.log(`\nDeployment info saved to: ${filename}`);
  
  return certificateAnchor;
}

// Execute deployment
main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error("Deployment failed:", error);
    process.exit(1);
  });
