#!/bin/bash

# Updated test script for Normal MQTT Broker
# Runs from experiments/normal/scripts/ directory

echo "=========================================="
echo "Starting Normal MQTT Broker Test"
echo "Broker: 4.221.224.138:1883"
echo "Config: 1 publisher, 10 subscribers"
echo "Messages: 100 (1 per second)"
echo "=========================================="

# Navigate to root directory
cd "$(dirname "$0")/../../.."

# Set environment for normal broker
export MQTT_BROKER_HOST=4.221.224.138

# Build images (first time only, or after changes)
echo ""
echo "Building Docker images..."
docker compose -f experiments/normal/configs/docker-compose.test-normal.yml build

# Start test clients
echo ""
echo "Starting test clients..."
docker compose -f experiments/normal/configs/docker-compose.test-normal.yml up

echo ""
echo "=========================================="
echo "Normal MQTT Test Complete"
echo "=========================================="
