#!/bin/bash

# Docker MQTT Client Test Script
# Simple distributed testing using Docker containers

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🐳 Docker MQTT Client Test"
echo "=========================="

# Load Azure broker IP from .env if available
NORMAL_ENV="../remote-testing/.env"
SPATIAL_ENV="../remote-testing/clients/.env.spatial"

NORMAL_BROKER="4.221.224.138"  # Default
SPATIAL_BROKER="102.37.63.42"  # Default

if [ -f "$NORMAL_ENV" ]; then
    NORMAL_BROKER=$(grep "MQTT_BROKER_HOST=" "$NORMAL_ENV" | cut -d'=' -f2)
    echo "📡 Normal broker from .env: $NORMAL_BROKER"
else
    echo "📡 Normal broker (default): $NORMAL_BROKER"
fi

if [ -f "$SPATIAL_ENV" ]; then
    SPATIAL_BROKER=$(grep "MQTT_BROKER_HOST=" "$SPATIAL_ENV" | cut -d'=' -f2)
    echo "🌐 Spatial broker from .env: $SPATIAL_BROKER"
else
    echo "🌐 Spatial broker (default): $SPATIAL_BROKER"
fi

# Parse command line arguments
BROKER_TYPE="normal"
TEST_TYPE="basic"

while [[ $# -gt 0 ]]; do
    case $1 in
        -b|--broker)
            BROKER_TYPE="$2"
            shift 2
            ;;
        -t|--test)
            TEST_TYPE="$2"
            shift 2
            ;;
        -h|--help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  -b, --broker TYPE    Broker type: normal, spatial (default: normal)"
            echo "  -t, --test TYPE      Test type: basic, load, custom (default: basic)"
            echo "  -h, --help           Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0                              # Basic test with normal broker"
            echo "  $0 -b spatial                   # Basic test with spatial broker"
            echo "  $0 -t load                      # Load test with normal broker"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Select broker
if [ "$BROKER_TYPE" = "spatial" ]; then
    BROKER_HOST="$SPATIAL_BROKER"
    echo "🎯 Using spatial broker: $BROKER_HOST"
else
    BROKER_HOST="$NORMAL_BROKER"
    echo "🎯 Using normal broker: $BROKER_HOST"
fi

# Update docker-compose with correct broker
sed "s/BROKER_HOST=.*/BROKER_HOST=$BROKER_HOST/g" docker-compose.yml > temp-compose.yml

echo ""
echo "🏗️  Building Docker images..."
docker build -t mqtt-client .

echo ""
echo "🧹 Cleaning up any existing containers..."
docker compose -f temp-compose.yml down 2>/dev/null || true

case $TEST_TYPE in
    "basic")
        echo ""
        echo "🚀 Running Basic Test (3 publishers, 2 subscribers)"
        echo "=================================================="
        
        # Start subscribers first
        echo "📥 Starting subscribers..."
        docker compose -f temp-compose.yml up -d subscriber-1 subscriber-2
        
        # Wait a moment
        sleep 2
        
        # Start publishers
        echo "📤 Starting publishers..."
        docker compose -f temp-compose.yml up publisher-1 publisher-2 publisher-3
        
        # Show logs
        echo ""
        echo "📊 Test Results:"
        echo "==============="
        docker compose -f temp-compose.yml logs
        ;;
        
    "load")
        echo ""
        echo "🚀 Running Load Test (scaled containers)"
        echo "========================================"
        
        # Start multiple subscribers
        echo "📥 Starting subscribers..."
        docker compose -f temp-compose.yml up -d subscriber-1 subscriber-2
        
        # Scale up publishers
        echo "📤 Starting scaled publishers..."
        docker compose -f temp-compose.yml up --scale publisher-1=3 --scale publisher-2=2 publisher-1 publisher-2
        
        # Show logs
        echo ""
        echo "📊 Load Test Results:"
        echo "===================="
        docker compose -f temp-compose.yml logs
        ;;
        
    "custom")
        echo ""
        echo "🚀 Running Custom Test (manual control)"
        echo "======================================="
        echo "Use docker compose commands to control containers:"
        echo ""
        echo "Available services:"
        echo "  publisher-1, publisher-2, publisher-3"
        echo "  subscriber-1, subscriber-2"
        echo ""
        echo "Examples:"
        echo "  docker compose -f temp-compose.yml up subscriber-1"
        echo "  docker compose -f temp-compose.yml up publisher-1 publisher-2"
        echo "  docker compose -f temp-compose.yml logs -f subscriber-1"
        echo "  docker compose -f temp-compose.yml down"
        ;;
        
    *)
        echo "❌ Unknown test type: $TEST_TYPE"
        exit 1
        ;;
esac

# Cleanup
echo ""
echo "🧹 Cleaning up..."
docker compose -f temp-compose.yml down 2>/dev/null || true
rm -f temp-compose.yml

echo "✅ Docker MQTT test complete!"