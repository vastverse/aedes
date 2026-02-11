#!/bin/bash

# Quick Azure Broker Test Script
# Test connectivity to your Azure MQTT brokers

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🔍 Testing Azure MQTT Broker Connectivity"
echo "========================================"

# Load broker IPs from .env files
NORMAL_ENV="$SCRIPT_DIR/../remote-testing/.env"
SPATIAL_ENV="$SCRIPT_DIR/../remote-testing/clients/.env.spatial"

# Get normal broker IP
if [ -f "$NORMAL_ENV" ]; then
    NORMAL_BROKER=$(grep "MQTT_BROKER_HOST=" "$NORMAL_ENV" | cut -d'=' -f2)
    echo "📁 Normal broker from $NORMAL_ENV: $NORMAL_BROKER"
else
    NORMAL_BROKER="4.221.224.138"  # Fallback
    echo "⚠️  No .env file found, using fallback: $NORMAL_BROKER"
fi

# Get spatial broker IP
if [ -f "$SPATIAL_ENV" ]; then
    SPATIAL_BROKER=$(grep "MQTT_BROKER_HOST=" "$SPATIAL_ENV" | cut -d'=' -f2)
    echo "📁 Spatial broker from $SPATIAL_ENV: $SPATIAL_BROKER"
else
    SPATIAL_BROKER="102.37.63.42"  # Fallback
    echo "⚠️  No spatial .env file found, using fallback: $SPATIAL_BROKER"
fi

PORT="1883"
echo ""

# Function to test broker connectivity
test_broker() {
    local broker=$1
    local name=$2
    
    echo -n "Testing $name ($broker:$PORT)... "
    
    if timeout 5 bash -c "</dev/tcp/$broker/$PORT" 2>/dev/null; then
        echo "✅ Connected!"
        return 0
    else
        echo "❌ Failed to connect"
        return 1
    fi
}

echo ""

# Test Normal Broker
if test_broker "$NORMAL_BROKER" "Normal MQTT Broker"; then
    NORMAL_OK=1
else
    NORMAL_OK=0
fi

# Test Spatial Broker  
if test_broker "$SPATIAL_BROKER" "Spatial MQTT Broker"; then
    SPATIAL_OK=1
else
    SPATIAL_OK=0
fi

echo ""
echo "📋 Summary:"
echo "==========="

if [ $NORMAL_OK -eq 1 ]; then
    echo "✅ Normal Broker ($NORMAL_BROKER): Ready for simulations"
else
    echo "❌ Normal Broker ($NORMAL_BROKER): Not accessible"
fi

if [ $SPATIAL_OK -eq 1 ]; then
    echo "✅ Spatial Broker ($SPATIAL_BROKER): Ready for spatial simulations"  
else
    echo "❌ Spatial Broker ($SPATIAL_BROKER): Not accessible"
fi

echo ""

if [ $NORMAL_OK -eq 1 ] || [ $SPATIAL_OK -eq 1 ]; then
    echo "🚀 You can run simulations with available brokers:"
    if [ $NORMAL_OK -eq 1 ]; then
        echo "   ./macbook-quickstart.sh --type local    # Uses Normal broker"
        echo "   ./macbook-quickstart.sh --type docker   # Uses Normal broker" 
        echo "   ./macbook-quickstart.sh --type compose  # Uses Normal broker"
    fi
    if [ $SPATIAL_OK -eq 1 ]; then
        echo "   python3 orchestrator.py azure-spatial-test.yaml  # Uses Spatial broker"
    fi
    exit 0
else
    echo "❌ No brokers are accessible. Please check:"
    echo "   1. Azure VMs are running"
    echo "   2. MQTT brokers are started on the VMs"
    echo "   3. Firewall allows port 1883"
    echo "   4. Network connectivity to Azure"
    exit 1
fi