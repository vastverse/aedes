#!/bin/bash

# MQTT Broker Test Script using actual MQTT clients
# More reliable than TCP connection tests

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🔍 Testing Azure MQTT Brokers (MQTT Protocol)"
echo "=============================================="

# Load broker IPs from .env files  
NORMAL_ENV="$SCRIPT_DIR/../remote-testing/.env"
SPATIAL_ENV="$SCRIPT_DIR/../remote-testing/clients/.env.spatial"

# Get normal broker IP
if [ -f "$NORMAL_ENV" ]; then
    NORMAL_BROKER=$(grep "MQTT_BROKER_HOST=" "$NORMAL_ENV" | cut -d'=' -f2)
    echo "📁 Normal broker from .env: $NORMAL_BROKER"
else
    NORMAL_BROKER="4.221.224.138"  # Fallback
    echo "⚠️  No .env file found, using fallback: $NORMAL_BROKER"
fi

# Get spatial broker IP
if [ -f "$SPATIAL_ENV" ]; then
    SPATIAL_BROKER=$(grep "MQTT_BROKER_HOST=" "$SPATIAL_ENV" | cut -d'=' -f2)
    echo "📁 Spatial broker from .env: $SPATIAL_BROKER"
else
    SPATIAL_BROKER="102.37.63.42"  # Fallback
    echo "⚠️  No spatial .env file found, using fallback: $SPATIAL_BROKER"
fi

echo ""

# Function to test MQTT broker with actual MQTT client
test_mqtt_broker() {
    local host=$1
    local name=$2
    
    echo -n "Testing $name ($host:1883) with MQTT... "
    
    # Create temporary test script
    cat > /tmp/mqtt_test.js << EOF
const mqtt = require('mqtt');
const client = mqtt.connect('mqtt://$host:1883', {
    clientId: 'connectivity-test-' + Math.random().toString(36).substr(2, 9),
    connectTimeout: 10000
});

let success = false;

client.on('connect', () => {
    console.log('MQTT_TEST_SUCCESS');
    success = true;
    client.end();
});

client.on('error', (err) => {
    console.log('MQTT_TEST_ERROR: ' + err.message);
    process.exit(1);
});

setTimeout(() => {
    if (!success) {
        console.log('MQTT_TEST_TIMEOUT');
        process.exit(1);
    }
}, 15000);
EOF

    # Run the test
    cd "$SCRIPT_DIR/.."
    if timeout 20 node /tmp/mqtt_test.js 2>/dev/null | grep -q "MQTT_TEST_SUCCESS"; then
        echo "✅ Connected!"
        rm -f /tmp/mqtt_test.js
        return 0
    else
        echo "❌ Failed to connect"
        rm -f /tmp/mqtt_test.js
        return 1
    fi
}

# Test brokers
NORMAL_OK=0
SPATIAL_OK=0

if test_mqtt_broker "$NORMAL_BROKER" "Normal MQTT Broker"; then
    NORMAL_OK=1
fi

if test_mqtt_broker "$SPATIAL_BROKER" "Spatial MQTT Broker"; then
    SPATIAL_OK=1
fi

echo ""
echo "📋 Summary:"
echo "==========="

if [ $NORMAL_OK -eq 1 ]; then
    echo "✅ Normal Broker ($NORMAL_BROKER): MQTT connection successful"
else
    echo "❌ Normal Broker ($NORMAL_BROKER): MQTT connection failed"
fi

if [ $SPATIAL_OK -eq 1 ]; then
    echo "✅ Spatial Broker ($SPATIAL_BROKER): MQTT connection successful"
else
    echo "❌ Spatial Broker ($SPATIAL_BROKER): MQTT connection failed"
fi

echo ""

if [ $NORMAL_OK -eq 1 ] || [ $SPATIAL_OK -eq 1 ]; then
    echo "🚀 Ready to run simulations:"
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
    echo "❌ No MQTT brokers are accessible via MQTT protocol"
    echo "   Note: TCP connectivity and MQTT connectivity can be different"
    exit 1
fi