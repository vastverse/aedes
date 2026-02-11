#!/bin/bash

# SSH Key Test Script
# Verify SSH connectivity to Azure VMs

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NORMAL_ENV="$SCRIPT_DIR/../remote-testing/.env"

echo "🔑 SSH Connection Test"
echo "====================="

if [ ! -f "$NORMAL_ENV" ]; then
    echo "❌ .env file not found: $NORMAL_ENV"
    exit 1
fi

# Source configuration
source "$NORMAL_ENV"

echo "📋 SSH Configuration:"
echo "   SSH Key: $SSH_KEY_PATH"
echo "   SSH User: $SSH_USERNAME" 
echo "   Target: $SSH_USERNAME@$MQTT_BROKER_HOST"
echo ""

# Check if SSH key exists
if [ ! -f "$SSH_KEY_PATH" ]; then
    echo "❌ SSH key not found: $SSH_KEY_PATH"
    echo ""
    echo "🔧 To create an SSH key:"
    echo "   ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa"
    echo ""
    echo "📤 Then copy to Azure VM:"
    echo "   ssh-copy-id -i ~/.ssh/id_rsa.pub $SSH_USERNAME@$MQTT_BROKER_HOST"
    exit 1
fi

# Check SSH key permissions
KEY_PERMS=$(stat -f "%A" "$SSH_KEY_PATH" 2>/dev/null || stat -c "%a" "$SSH_KEY_PATH" 2>/dev/null)
if [ "$KEY_PERMS" != "600" ]; then
    echo "⚠️  SSH key permissions: $KEY_PERMS (should be 600)"
    echo "🔧 Fixing permissions..."
    chmod 600 "$SSH_KEY_PATH"
    echo "   ✅ SSH key permissions set to 600"
fi

echo "🔍 Testing SSH connection..."
echo "=========================="

# Test basic SSH connection
if ssh -i "$SSH_KEY_PATH" -o ConnectTimeout=10 -o BatchMode=yes "$SSH_USERNAME@$MQTT_BROKER_HOST" "echo 'Hello from Azure VM!'; hostname; whoami; pwd" 2>/dev/null; then
    echo ""
    echo "✅ SSH Connection Successful!"
    echo ""
    
    # Check if aedes repository exists
    echo "📁 Checking for aedes repository on VM..."
    if ssh -i "$SSH_KEY_PATH" "$SSH_USERNAME@$MQTT_BROKER_HOST" "[ -d 'aedes' ] && echo 'aedes directory exists' || echo 'aedes directory NOT found'" 2>/dev/null; then
        echo ""
        
        # Check Docker
        echo "🐳 Checking Docker status..."
        ssh -i "$SSH_KEY_PATH" "$SSH_USERNAME@$MQTT_BROKER_HOST" "docker --version && docker ps" 2>/dev/null || echo "   ❌ Docker not accessible (may need sudo)"
        
        echo ""
        echo "🚀 Ready to start brokers! Run:"
        echo "   ./start-azure-brokers.sh"
    fi
    
else
    echo "❌ SSH Connection Failed!"
    echo ""
    echo "🔧 Troubleshooting Steps:"
    echo "   1. Check if Azure VM is running:"
    echo "      az vm show -g $AZURE_RESOURCE_GROUP -n $AZURE_VM_NAME --show-details --query powerState"
    echo ""
    echo "   2. Start VM if stopped:"
    echo "      az vm start -g $AZURE_RESOURCE_GROUP -n $AZURE_VM_NAME"
    echo ""
    echo "   3. Add SSH key to VM (if not done):"
    echo "      ssh-copy-id -i $SSH_KEY_PATH.pub $SSH_USERNAME@$MQTT_BROKER_HOST"
    echo ""
    echo "   4. Test manual SSH:"
    echo "      ssh -i $SSH_KEY_PATH $SSH_USERNAME@$MQTT_BROKER_HOST"
    
    exit 1
fi