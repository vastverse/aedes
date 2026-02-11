#!/bin/bash

# Azure VM Management Script
# Start VMs and MQTT brokers using SSH authentication

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🔐 Azure VM Management & Broker Startup"
echo "======================================="

# Load configuration from .env files
NORMAL_ENV="$SCRIPT_DIR/../remote-testing/.env"
SPATIAL_ENV="$SCRIPT_DIR/../remote-testing/clients/.env.spatial"

if [ ! -f "$NORMAL_ENV" ]; then
    echo "❌ Normal .env file not found: $NORMAL_ENV"
    exit 1
fi

# Source the normal .env file
source "$NORMAL_ENV"

# Get spatial broker IP if available
if [ -f "$SPATIAL_ENV" ]; then
    SPATIAL_BROKER_HOST=$(grep "MQTT_BROKER_HOST=" "$SPATIAL_ENV" | cut -d'=' -f2)
else
    SPATIAL_BROKER_HOST=""
fi

echo "📋 Configuration:"
echo "   Normal Broker: $MQTT_BROKER_HOST"
echo "   Spatial Broker: ${SPATIAL_BROKER_HOST:-Not configured}"
echo "   SSH Key: $SSH_KEY_PATH"
echo "   SSH User: $SSH_USERNAME"
echo ""

# Function to test SSH connectivity
test_ssh() {
    local host=$1
    local name=$2
    
    echo "🔑 Testing SSH connection to $name ($host)..."
    
    if ssh -i "$SSH_KEY_PATH" -o ConnectTimeout=10 -o BatchMode=yes "$SSH_USERNAME@$host" "echo 'SSH OK'" 2>/dev/null; then
        echo "   ✅ SSH connection successful"
        return 0
    else
        echo "   ❌ SSH connection failed"
        return 1
    fi
}

# Function to start broker on VM
start_broker() {
    local host=$1
    local broker_type=$2
    local name=$3
    
    echo "🚀 Starting $name on $host..."
    
    # Check if aedes directory exists and start broker
    ssh -i "$SSH_KEY_PATH" "$SSH_USERNAME@$host" << EOF
        echo "📁 Checking for aedes directory..."
        if [ -d "aedes" ]; then
            cd aedes/remote-testing/brokers
            echo "🐳 Starting $broker_type broker..."
            docker compose -f docker-compose.broker-$broker_type.yml up -d
            echo "📊 Checking broker status..."
            docker compose -f docker-compose.broker-$broker_type.yml ps
            echo "🔍 Checking if port 1883 is listening..."
            netstat -tlnp | grep 1883 || echo "Port 1883 not yet listening"
        else
            echo "❌ aedes directory not found. Please clone the repository first:"
            echo "   git clone https://github.com/vastverse/aedes.git"
        fi
EOF
    
    if [ $? -eq 0 ]; then
        echo "   ✅ $name broker startup completed"
        return 0
    else
        echo "   ❌ $name broker startup failed"
        return 1
    fi
}

# Test SSH connections
echo "🔑 Testing SSH Connectivity"
echo "============================"

NORMAL_SSH_OK=0
SPATIAL_SSH_OK=0

if test_ssh "$MQTT_BROKER_HOST" "Normal Broker VM"; then
    NORMAL_SSH_OK=1
fi

if [ -n "$SPATIAL_BROKER_HOST" ]; then
    if test_ssh "$SPATIAL_BROKER_HOST" "Spatial Broker VM"; then
        SPATIAL_SSH_OK=1
    fi
fi

echo ""

# Start brokers
echo "🚀 Starting MQTT Brokers"
echo "========================"

if [ $NORMAL_SSH_OK -eq 1 ]; then
    start_broker "$MQTT_BROKER_HOST" "normal" "Normal MQTT Broker"
else
    echo "⚠️  Skipping normal broker (SSH connection failed)"
fi

if [ $SPATIAL_SSH_OK -eq 1 ] && [ -n "$SPATIAL_BROKER_HOST" ]; then
    start_broker "$SPATIAL_BROKER_HOST" "spatial" "Spatial MQTT Broker"
elif [ -n "$SPATIAL_BROKER_HOST" ]; then
    echo "⚠️  Skipping spatial broker (SSH connection failed)"
else
    echo "⚠️  Skipping spatial broker (not configured)"
fi

# Wait a moment for brokers to start
echo ""
echo "⏳ Waiting 10 seconds for brokers to initialize..."
sleep 10

# Test broker connectivity
echo ""
echo "🔍 Testing Broker Connectivity"
echo "=============================="
./test-azure-brokers.sh

echo ""
echo "✅ Azure VM Management Complete!"
echo "================================"

if [ $NORMAL_SSH_OK -eq 1 ] || [ $SPATIAL_SSH_OK -eq 1 ]; then
    echo "🚀 Ready to run simulations:"
    echo "   ./macbook-quickstart.sh --type local"
    echo "   ./macbook-quickstart.sh --type docker"
    echo "   python3 orchestrator.py azure-spatial-test.yaml"
else
    echo "❌ No brokers accessible. Check SSH configuration:"
    echo "   1. Ensure SSH key exists: $SSH_KEY_PATH"
    echo "   2. Key has correct permissions: chmod 600 $SSH_KEY_PATH"
    echo "   3. Key is added to Azure VM authorized_keys"
    echo "   4. VMs are running in Azure Portal"
fi