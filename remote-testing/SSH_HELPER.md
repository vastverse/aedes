# SSH Helper Guide

Quick reference for SSH connections and key management.

## Setup .env File

```bash
cd remote-testing

# Copy example to create your .env
cp .env.example .env

# Edit with your values
nano .env
```

Your `.env` file:
```env
MQTT_BROKER_HOST=20.123.45.67
SSH_KEY_PATH=~/.ssh/mqtt-broker-key.pem
SSH_USERNAME=azureuser
AZURE_RESOURCE_GROUP=mqtt-broker-rg
AZURE_VM_NAME=mqtt-broker-vm
```

## Store SSH Key Safely

### Option 1: Store in ~/.ssh (Recommended)

```bash
# Move downloaded key to SSH directory
mv ~/Downloads/mqtt-broker-key.pem ~/.ssh/

# Set correct permissions
chmod 400 ~/.ssh/mqtt-broker-key.pem

# Update .env to point to this location
# SSH_KEY_PATH=~/.ssh/mqtt-broker-key.pem
```

### Option 2: Store in Project (NOT recommended, but possible)

```bash
# Create ssh_keys directory (already in .gitignore)
mkdir -p remote-testing/ssh_keys

# Move key there
mv ~/Downloads/mqtt-broker-key.pem remote-testing/ssh_keys/

# Set permissions
chmod 400 remote-testing/ssh_keys/mqtt-broker-key.pem

# Update .env
# SSH_KEY_PATH=./ssh_keys/mqtt-broker-key.pem
```

## Helper Scripts

### Create SSH Alias

Add to your `~/.ssh/config`:

```bash
# Edit SSH config
nano ~/.ssh/config

# Add this:
Host mqtt-broker
    HostName 20.123.45.67
    User azureuser
    IdentityFile ~/.ssh/mqtt-broker-key.pem
    StrictHostKeyChecking no
```

Now you can connect with just:
```bash
ssh mqtt-broker
```

### Quick Connect Script

Create `remote-testing/ssh-connect.sh`:

```bash
#!/bin/bash
# Quick SSH connection script

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Connect
ssh -i ${SSH_KEY_PATH} ${SSH_USERNAME}@${MQTT_BROKER_HOST}
```

Make it executable:
```bash
chmod +x remote-testing/ssh-connect.sh

# Use it:
./remote-testing/ssh-connect.sh
```

### Copy Files to VM Script

Create `remote-testing/copy-to-vm.sh`:

```bash
#!/bin/bash
# Copy project files to VM

if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

echo "Copying files to VM..."
scp -i ${SSH_KEY_PATH} -r ../Dockerfile ../aedes.js ../lib ../broker.js \
    ${SSH_USERNAME}@${MQTT_BROKER_HOST}:~/aedes/

echo "Done!"
```

## Load Environment Variables

### In Your Shell

```bash
# Load .env variables
cd remote-testing
source <(cat .env | grep -v '^#' | sed 's/^/export /')

# Or with this command
export $(cat .env | grep -v '^#' | xargs)

# Now you can use them
echo $MQTT_BROKER_HOST
ssh -i $SSH_KEY_PATH $SSH_USERNAME@$MQTT_BROKER_HOST
```

### In Docker Compose

Docker Compose automatically loads `.env` files:

```bash
cd remote-testing/clients

# Create your .env file
cp .env.example .env
nano .env

# Docker compose will use it automatically
docker compose -f docker-compose.clients-normal.yml up
```

## Security Checklist

✅ SSH keys have permission 400:
```bash
ls -la ~/.ssh/mqtt-broker-key.pem
# Should show: -r-------- 1 user group
```

✅ `.env` is in `.gitignore`:
```bash
grep ".env" ../.gitignore
# Should show: .env
```

✅ Never commit keys:
```bash
git status
# Should NOT show .env or .pem files
```

✅ Use example files for sharing:
```bash
# Share .env.example (without real values)
git add .env.example
git commit -m "Add environment config example"
```

## Troubleshooting

### Permission Denied (SSH)

```bash
# Fix key permissions
chmod 400 ~/.ssh/mqtt-broker-key.pem

# Check ownership
ls -la ~/.ssh/mqtt-broker-key.pem

# Should be owned by you, not root
```

### Can't Find SSH Key

```bash
# Find all .pem files
find ~ -name "*.pem" 2>/dev/null

# Check Downloads folder
ls -la ~/Downloads/*.pem
```

### Wrong Key Error

```bash
# Test which key is being used
ssh -vvv -i ~/.ssh/mqtt-broker-key.pem azureuser@YOUR_IP

# Look for "Offering public key" lines
```

### Azure CLI Not Finding VM

```bash
# Login again
az login

# List all VMs
az vm list --output table

# Get specific VM details
az vm show --resource-group mqtt-broker-rg --name mqtt-broker-vm
```

## Quick Commands Reference

```bash
# Load environment
source <(cat .env | grep -v '^#' | sed 's/^/export /')

# SSH to VM
ssh -i $SSH_KEY_PATH $SSH_USERNAME@$MQTT_BROKER_HOST

# Copy file to VM
scp -i $SSH_KEY_PATH file.txt $SSH_USERNAME@$MQTT_BROKER_HOST:~/

# Copy directory to VM
scp -i $SSH_KEY_PATH -r mydir/ $SSH_USERNAME@$MQTT_BROKER_HOST:~/

# Run command on VM remotely
ssh -i $SSH_KEY_PATH $SSH_USERNAME@$MQTT_BROKER_HOST "docker ps"

# Test MQTT connection
nc -zv $MQTT_BROKER_HOST 1883

# Run tests with environment
docker compose -f clients/docker-compose.clients-normal.yml up
```
