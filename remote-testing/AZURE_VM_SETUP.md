# Azure VM Setup for MQTT Broker

This guide walks you through creating an Azure VM and deploying MQTT brokers.

## Prerequisites

- Azure account (free tier works fine)
- Azure CLI installed (optional, but recommended)

---

## Option 1: Azure Portal (Web Interface)

### Step 1: Create Virtual Machine

1. **Go to Azure Portal**: https://portal.azure.com

2. **Create a Resource**:
   - Click "Create a resource"
   - Search for "Virtual Machine"
   - Click "Create"

3. **Configure Basics**:
   ```
   Subscription: [Your subscription]
   Resource group: Create new → "mqtt-broker-rg"
   
   Virtual machine name: mqtt-broker-vm
   Region: Choose closest to you (e.g., East US)
   
   Image: Ubuntu Server 22.04 LTS - Gen2
   Size: Standard B1s (1 vCPU, 1 GB RAM) - cheapest option
          OR Standard B2s (2 vCPU, 4 GB RAM) - recommended for testing
   
   Authentication type: SSH public key
   Username: azureuser
   SSH public key source: Generate new key pair
   Key pair name: mqtt-broker-key
   ```

4. **Configure Networking**:
   - Virtual network: Create new (default)
   - Subnet: default
   - Public IP: Create new
   - **NIC network security group**: Advanced
   - **Configure network security group**: Create new
   
   **Add Inbound Port Rules**:
   - Click "Add an inbound rule"
   
   **Rule 1 - SSH:**
   ```
   Source: My IP address
   Source port ranges: *
   Destination: Any
   Service: SSH
   Destination port ranges: 22
   Protocol: TCP
   Action: Allow
   Priority: 300
   Name: AllowSSH
   ```
   
   **Rule 2 - MQTT:**
   ```
   Source: Any (or specific IPs for security)
   Source port ranges: *
   Destination: Any
   Service: Custom
   Destination port ranges: 1883
   Protocol: TCP
   Action: Allow
   Priority: 310
   Name: AllowMQTT
   ```
   
   **Rule 3 - VAST (for spatial broker only):**
   ```
   Source: Any
   Source port ranges: *
   Destination: Any
   Service: Custom
   Destination port ranges: 37777
   Protocol: TCP
   Action: Allow
   Priority: 320
   Name: AllowVAST
   ```

5. **Review + Create**:
   - Click "Review + create"
   - Click "Create"
   - **Download your private key** when prompted (mqtt-broker-key.pem)
   - Wait for deployment (2-3 minutes)

6. **Get Your VM's IP Address**:
   - After deployment, go to the VM resource
   - Copy the "Public IP address" (e.g., 20.123.45.67)

---

## Option 2: Azure CLI (Command Line)

### Install Azure CLI

**macOS:**
```bash
brew update && brew install azure-cli
```

**Linux:**
```bash
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
```

**Windows:**
```powershell
# Download from: https://aka.ms/installazurecliwindows
```

### Login to Azure

```bash
az login
```

### Create VM with Script

```bash
# Set variables
RESOURCE_GROUP="mqtt-broker-rg"
LOCATION="eastus"
VM_NAME="mqtt-broker-vm"
VM_SIZE="Standard_B2s"  # 2 vCPU, 4GB RAM
# Use "Standard_B1s" for cheapest (1 vCPU, 1GB RAM)

# Create resource group
az group create \
  --name $RESOURCE_GROUP \
  --location $LOCATION

# Create VM
az vm create \
  --resource-group $RESOURCE_GROUP \
  --name $VM_NAME \
  --image Ubuntu2204 \
  --size $VM_SIZE \
  --admin-username azureuser \
  --generate-ssh-keys \
  --public-ip-sku Standard

# Open ports
# SSH (22)
az vm open-port \
  --resource-group $RESOURCE_GROUP \
  --name $VM_NAME \
  --port 22 \
  --priority 300

# MQTT (1883)
az vm open-port \
  --resource-group $RESOURCE_GROUP \
  --name $VM_NAME \
  --port 1883 \
  --priority 310

# VAST (37777) - for spatial broker
az vm open-port \
  --resource-group $RESOURCE_GROUP \
  --name $VM_NAME \
  --port 37777 \
  --priority 320

# Get public IP
az vm show \
  --resource-group $RESOURCE_GROUP \
  --name $VM_NAME \
  --show-details \
  --query publicIps \
  --output tsv
```

---

## Step 2: Connect to Your VM

### Set SSH Key Permissions (if downloaded from portal)

```bash
chmod 400 ~/Downloads/mqtt-broker-key.pem
```

### SSH to VM

```bash
# If you used Azure Portal:
ssh -i ~/Downloads/mqtt-broker-key.pem azureuser@YOUR_VM_IP

# If you used Azure CLI (it uses your default SSH key):
ssh azureuser@YOUR_VM_IP
```

Example:
```bash
ssh -i ~/Downloads/mqtt-broker-key.pem azureuser@20.123.45.67
```

---

## Step 3: Install Docker on VM

Once connected to your VM:

```bash
# Update packages
sudo apt-get update

# Install required packages
sudo apt-get install -y \
    apt-transport-https \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Add Docker's official GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Set up stable repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add your user to docker group (to run docker without sudo)
sudo usermod -aG docker $USER

# Apply group changes
newgrp docker

# Verify installation
docker --version
docker compose version
```

Expected output:
```
Docker version 28.x.x
Docker Compose version v2.x.x
```

---

## Step 4: Deploy Your Code to VM

### Option A: Using Git (Recommended)

```bash
# On VM
cd ~
git clone https://github.com/vastverse/aedes.git
cd aedes
git checkout spmqtt
```

### Option B: Using SCP (Copy from Local)

```bash
# On your local machine
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

# Copy to VM
scp -i ~/Downloads/mqtt-broker-key.pem -r remote-testing azureuser@YOUR_VM_IP:~/

# SSH to VM
ssh -i ~/Downloads/mqtt-broker-key.pem azureuser@YOUR_VM_IP

# On VM - also need parent directory files
cd ~
mkdir -p aedes
# Copy Dockerfile, aedes.js, lib, etc. from local to VM
# (You'll need to copy the full aedes directory structure)
```

### Option C: Create Files Manually

If repo is private or you prefer manual setup:

```bash
# On VM
mkdir -p ~/aedes/remote-testing/brokers
cd ~/aedes

# Create necessary files (Dockerfile, aedes.js, lib/, etc.)
# You can paste the content or use scp to transfer
```

---

## Step 5: Start the Broker

### For Normal MQTT Broker:

```bash
cd ~/aedes/remote-testing/brokers

# Build and start
docker compose -f docker-compose.broker-normal.yml up -d

# Check status
docker ps

# View logs
docker logs -f aedes-broker-normal
```

### For Spatial MQTT Broker:

```bash
cd ~/aedes/remote-testing/brokers

# Build and start
docker compose -f docker-compose.broker-spatial.yml up -d

# Check status
docker ps

# View logs
docker logs -f aedes-broker-spatial
```

---

## Step 6: Verify Broker is Running

### From VM:

```bash
# Check if port is listening
sudo netstat -tlnp | grep 1883

# Test locally
docker exec aedes-broker-normal node -e "require('net').createConnection(1883, '127.0.0.1', function(){console.log('OK'); process.exit(0)})"
```

### From Your Local Machine:

```bash
# Test connectivity
nc -zv YOUR_VM_IP 1883

# Or with telnet
telnet YOUR_VM_IP 1883
```

If successful, you'll see:
```
Connection to 20.123.45.67 port 1883 [tcp/*] succeeded!
```

---

## Step 7: Run Tests from Local Machine

```bash
# On your local machine
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes/remote-testing/clients

# Set broker IP
export MQTT_BROKER_HOST=YOUR_VM_IP  # e.g., 20.123.45.67

# Create logs directory
mkdir -p ../logs

# Run tests
docker compose -f docker-compose.clients-normal.yml up

# Watch logs in another terminal
while true; do clear; wc -l ../logs/*.jsonl 2>/dev/null; sleep 1; done
```

---

## Cost Management

### Estimated Costs (USD/month):

| VM Size | vCPU | RAM | Storage | ~Cost/Month |
|---------|------|-----|---------|-------------|
| B1s | 1 | 1 GB | 4 GB | $7.59 |
| B2s | 2 | 4 GB | 8 GB | $30.37 |
| B1ms | 1 | 2 GB | 4 GB | $15.18 |

### Stop VM When Not Testing:

```bash
# Stop (deallocate) to avoid charges
az vm deallocate \
  --resource-group mqtt-broker-rg \
  --name mqtt-broker-vm

# Start when needed
az vm start \
  --resource-group mqtt-broker-rg \
  --name mqtt-broker-vm
```

Or in Azure Portal:
- Go to your VM
- Click "Stop" button at top
- Click "Start" to resume

**Note:** Stopped (deallocated) VMs only charge for storage (~$1/month), not compute.

### Delete Resources When Done:

```bash
# Delete entire resource group (VM, disk, network, IP)
az group delete \
  --name mqtt-broker-rg \
  --yes \
  --no-wait
```

---

## Troubleshooting

### Can't connect via SSH

```bash
# Check NSG rules in Azure Portal
# Ensure your current IP is allowed for SSH (port 22)

# Get your current public IP
curl ifconfig.me

# Update NSG rule to allow your IP
```

### Docker permission denied

```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Logout and login again
exit
ssh azureuser@YOUR_VM_IP
```

### MQTT port not accessible

```bash
# On VM - check if container is running
docker ps

# Check if port is open
sudo netstat -tlnp | grep 1883

# Check firewall
sudo ufw status
sudo ufw allow 1883/tcp

# Check Azure NSG rules in portal
```

### Out of disk space

```bash
# Check disk usage
df -h

# Clean up Docker
docker system prune -a --volumes

# Resize disk in Azure Portal if needed
```

---

## Security Best Practices

### 1. Restrict SSH Access

```bash
# In Azure Portal → NSG → Inbound rules
# Change SSH rule source from "Any" to "My IP address"
```

### 2. Use Key-Based Authentication Only

```bash
# Disable password authentication (on VM)
sudo vim /etc/ssh/sshd_config

# Set: PasswordAuthentication no
# Save and restart SSH
sudo systemctl restart ssh
```

### 3. Keep System Updated

```bash
# On VM - run regularly
sudo apt-get update
sudo apt-get upgrade -y
```

### 4. Add MQTT Authentication

(Requires modifying broker code to add username/password authentication)

---

## Quick Reference Commands

```bash
# SSH to VM
ssh -i ~/Downloads/mqtt-broker-key.pem azureuser@YOUR_VM_IP

# Start broker
docker compose -f docker-compose.broker-normal.yml up -d

# Stop broker
docker compose -f docker-compose.broker-normal.yml down

# View logs
docker logs -f aedes-broker-normal

# Restart broker
docker compose -f docker-compose.broker-normal.yml restart

# Check status
docker ps

# Stop VM (save money)
az vm deallocate --resource-group mqtt-broker-rg --name mqtt-broker-vm

# Start VM
az vm start --resource-group mqtt-broker-rg --name mqtt-broker-vm

# Get VM IP
az vm show --resource-group mqtt-broker-rg --name mqtt-broker-vm --show-details --query publicIps -o tsv
```

---

## Next Steps

After VM is running:

1. ✅ Test connection: `nc -zv YOUR_VM_IP 1883`
2. ✅ Run client tests: `docker compose -f docker-compose.clients-normal.yml up`
3. ✅ Analyze logs: `python3 ../analyze_logs.py ../logs/pub1.jsonl`
4. ✅ Compare normal vs spatial performance

---

## Alternative Cloud Providers

The same setup works on other providers:

- **AWS EC2**: Similar to Azure, use Ubuntu AMI
- **Google Cloud**: Use Compute Engine with Ubuntu
- **DigitalOcean**: Create Ubuntu Droplet (simpler interface)
- **Linode**: Similar to DigitalOcean

Just ensure ports 1883 (and 37777 for spatial) are open in their respective firewalls.
