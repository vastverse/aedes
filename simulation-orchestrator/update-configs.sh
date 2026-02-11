#!/bin/bash

# Update Simulation Configs from .env files
# This script reads broker IPs from .env files and updates all simulation configs

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🔧 Updating Simulation Configs from .env Files"
echo "==============================================="

# Load broker IPs from .env files
NORMAL_ENV="$SCRIPT_DIR/../remote-testing/.env"
SPATIAL_ENV="$SCRIPT_DIR/../remote-testing/clients/.env.spatial"

# Get normal broker IP
if [ -f "$NORMAL_ENV" ]; then
    NORMAL_BROKER=$(grep "MQTT_BROKER_HOST=" "$NORMAL_ENV" | cut -d'=' -f2)
    echo "📡 Normal broker from .env: $NORMAL_BROKER"
else
    echo "❌ Normal .env file not found: $NORMAL_ENV"
    exit 1
fi

# Get spatial broker IP
if [ -f "$SPATIAL_ENV" ]; then
    SPATIAL_BROKER=$(grep "MQTT_BROKER_HOST=" "$SPATIAL_ENV" | cut -d'=' -f2)
    echo "🌐 Spatial broker from .env: $SPATIAL_BROKER"
else
    echo "❌ Spatial .env file not found: $SPATIAL_ENV"
    exit 1
fi

echo ""

# Update normal broker configs
echo "📝 Updating normal broker configurations..."

for config in macbook-local-test.yaml macbook-docker-test.yaml docker-compose-test.yaml example-simulation.yaml; do
    if [ -f "$config" ]; then
        # Create backup
        cp "$config" "$config.backup"
        
        # Update broker host
        sed -i '' "s/host: \"[0-9.]*\"/host: \"$NORMAL_BROKER\"/" "$config"
        
        echo "   ✅ Updated $config"
    else
        echo "   ⚠️  Config not found: $config"
    fi
done

# Update spatial broker config
echo "📝 Updating spatial broker configuration..."
if [ -f "azure-spatial-test.yaml" ]; then
    cp "azure-spatial-test.yaml" "azure-spatial-test.yaml.backup"
    sed -i '' "s/host: \"[0-9.]*\"/host: \"$SPATIAL_BROKER\"/" "azure-spatial-test.yaml"
    echo "   ✅ Updated azure-spatial-test.yaml"
else
    echo "   ⚠️  Config not found: azure-spatial-test.yaml"
fi

# Update docker-compose to remove hardcoded IPs
if [ -f "docker-compose-sim.yml" ]; then
    echo "📝 Updating docker-compose configuration..."
    cp "docker-compose-sim.yml" "docker-compose-sim.yml.backup"
    # No need to update docker-compose since it uses the YAML configs
    echo "   ✅ Docker-compose uses YAML configs (no changes needed)"
fi

echo ""
echo "✅ Configuration Update Complete!"
echo "================================="
echo "Normal broker configurations updated to: $NORMAL_BROKER"
echo "Spatial broker configuration updated to: $SPATIAL_BROKER"
echo ""
echo "🚀 You can now run:"
echo "   ./test-azure-brokers.sh              # Test connectivity"
echo "   ./macbook-quickstart.sh --type local # Run simulation"

# Test connectivity
echo ""
echo "🔍 Testing connectivity..."
./test-azure-brokers.sh