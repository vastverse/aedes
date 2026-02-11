#!/bin/bash

# Updated test script for Spatial MQTT Broker
# Runs from experiments/spatial/scripts/ directory

echo "=========================================="
echo "Starting Spatial MQTT Broker Test"
echo "Broker: 102.37.63.42:1883 + 37777 (VAST)"
echo "Config: 1 publisher, 10 subscribers"
echo "Messages: 100 (1 per second)"
echo "Publisher: (50,50) radius 10"
echo "Subscribers: Various positions, radius 50"
echo "=========================================="

# Navigate to root directory
cd "$(dirname "$0")/../../.."

# Set environment for spatial broker
export MQTT_BROKER_HOST=102.37.63.42

# Build images (first time only, or after changes)
echo ""
echo "Building Docker images..."
docker compose -f experiments/spatial/configs/docker-compose.test-spatial.yml build

# Start test clients
echo ""
echo "Starting test clients..."
docker compose -f experiments/spatial/configs/docker-compose.test-spatial.yml up

echo ""
echo "=========================================="
echo "Spatial MQTT Test Complete"
echo "=========================================="
