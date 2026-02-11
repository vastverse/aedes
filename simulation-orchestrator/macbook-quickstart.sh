#!/bin/bash

# MacBook MQTT Simulation Quick Start Script
# This script helps you run distributed MQTT simulations on your MacBook

set -e  # Exit on any error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🍎 MacBook MQTT Simulation Quick Start"
echo "======================================"

# Function to get MacBook IP
get_macbook_ip() {
    local ip=$(ifconfig | grep "inet " | grep -v 127.0.0.1 | head -1 | awk '{print $2}')
    echo "$ip"
}

# Function to check if port is available
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "❌ Port $port is already in use"
        return 1
    else
        echo "✅ Port $port is available"
        return 0
    fi
}

# Function to wait for service
wait_for_service() {
    local host=$1
    local port=$2
    local timeout=${3:-30}
    
    echo "⏳ Waiting for $host:$port to be ready..."
    for i in $(seq 1 $timeout); do
        if nc -z "$host" "$port" 2>/dev/null; then
            echo "✅ $host:$port is ready!"
            return 0
        fi
        sleep 1
    done
    echo "❌ $host:$port failed to become ready within ${timeout}s"
    return 1
}

# Parse command line arguments
SIMULATION_TYPE="local"
SIMULATION_TIME=""

while [[ $# -gt 0 ]]; do
    case $1 in
        -t|--type)
            SIMULATION_TYPE="$2"
            shift 2
            ;;
        --time)
            SIMULATION_TIME="$2"
            shift 2
            ;;
        -h|--help)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  -t, --type TYPE    Simulation type: local, docker, compose (default: local)"
            echo "  --time TIME        Simulation start time (ISO format, default: +2 minutes)"
            echo "  -h, --help         Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0                                    # Run local simulation"
            echo "  $0 -t docker                         # Run MacBook + Docker"
            echo "  $0 -t compose                        # Run full Docker Compose"
            echo "  $0 --time '2025-01-15T20:30:00Z'     # Run at specific time"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Set default simulation time if not provided
if [ -z "$SIMULATION_TIME" ]; then
    SIMULATION_TIME=$(date -u -v+2M '+%Y-%m-%dT%H:%M:%SZ' 2>/dev/null || date -u -d '+2 minutes' '+%Y-%m-%dT%H:%M:%SZ')
fi

echo "📋 Configuration:"
echo "   Type: $SIMULATION_TYPE"
echo "   Start Time: $SIMULATION_TIME"
echo "   MacBook IP: $(get_macbook_ip)"
echo ""

case $SIMULATION_TYPE in
    "local")
        echo "🚀 Running Local MacBook Simulation"
        echo "===================================="
        
        # Check required ports (skip 1883 since using Azure broker)
        for port in 8080 8081 8082; do
            if ! check_port $port; then
                echo "Please stop the service using port $port and try again"
                exit 1
            fi
        done
        
        # Update simulation config with current time
        sed "s/start_time: .*/start_time: \"$SIMULATION_TIME\"/" macbook-local-test.yaml > temp-local-test.yaml
        
        # Load broker IP from .env file
        NORMAL_ENV="$SCRIPT_DIR/../remote-testing/.env"
        if [ -f "$NORMAL_ENV" ]; then
            AZURE_BROKER=$(grep "MQTT_BROKER_HOST=" "$NORMAL_ENV" | cut -d'=' -f2)
            echo "📁 Using broker from .env: $AZURE_BROKER"
        else
            AZURE_BROKER="4.221.224.138"  # Fallback
            echo "⚠️  No .env file, using fallback: $AZURE_BROKER"
        fi
        
        # Check Azure broker connectivity
        echo "📡 Checking Azure MQTT broker connectivity..."
        if ! wait_for_service "$AZURE_BROKER" 1883 10; then
            echo "❌ Cannot connect to Azure broker at $AZURE_BROKER:1883"
            echo "   Please ensure your Azure broker is running and accessible"
            exit 1
        fi
        
        # Start node agents in background
        echo "🤖 Starting Node.js MQTT agents..."
        AGENT_PORT=8080 node node-mqtt-agent.js &
        AGENT1_PID=$!
        
        AGENT_PORT=8081 node node-mqtt-agent.js &
        AGENT2_PID=$!
        
        AGENT_PORT=8082 node node-mqtt-agent.js &
        AGENT3_PID=$!
        
        # Wait for agents
        wait_for_service localhost 8080
        wait_for_service localhost 8081
        wait_for_service localhost 8082
        
        # Run orchestrator
        echo "🎯 Running orchestrator..."
        /Users/vo/Documents/vast_dev/vast_js_experiments/aedes/.venv/bin/python orchestrator.py temp-local-test.yaml
        
        # Cleanup
        echo "🧹 Cleaning up..."
        kill $AGENT1_PID $AGENT2_PID $AGENT3_PID 2>/dev/null || true
        rm -f temp-local-test.yaml
        ;;
        
    "docker")
        echo "🐳 Running MacBook + Docker Simulation"
        echo "====================================="
        
        MACBOOK_IP=$(get_macbook_ip)
        
        # Check required ports
        for port in 1883 8080; do
            if ! check_port $port; then
                echo "Please stop the service using port $port and try again"
                exit 1
            fi
        done
        
        # Update simulation config
        sed "s/start_time: .*/start_time: \"$SIMULATION_TIME\"/" macbook-docker-test.yaml | \
        sed "s/ip: \"192.168.1.105\"/ip: \"$MACBOOK_IP\"/" > temp-docker-test.yaml
        
        # Load broker IP from .env file
        NORMAL_ENV="$SCRIPT_DIR/../remote-testing/.env"
        if [ -f "$NORMAL_ENV" ]; then
            AZURE_BROKER=$(grep "MQTT_BROKER_HOST=" "$NORMAL_ENV" | cut -d'=' -f2)
            echo "📁 Using broker from .env: $AZURE_BROKER"
        else
            AZURE_BROKER="4.221.224.138"  # Fallback
            echo "⚠️  No .env file, using fallback: $AZURE_BROKER"
        fi
        
        # Check Azure broker connectivity
        echo "📡 Checking Azure MQTT broker connectivity..."
        if ! wait_for_service "$AZURE_BROKER" 1883 10; then
            echo "❌ Cannot connect to Azure broker at $AZURE_BROKER:1883"
            echo "   Please ensure your Azure broker is running and accessible"
            exit 1
        fi
        
        # Start MacBook agent
        echo "🤖 Starting MacBook agent..."
        AGENT_PORT=8080 python3 node-agent.py &
        MACBOOK_AGENT_PID=$!
        
        wait_for_service localhost 8080
        
        # Start Docker agents
        echo "🐳 Starting Docker agents..."
        docker run -d --name mqtt-agent-1 -p 8081:8080 \
            -v "$(pwd)":/app \
            python:3.9-slim \
            bash -c "cd /app && pip install pyyaml paho-mqtt requests && AGENT_PORT=8080 python3 node-agent.py"
            
        docker run -d --name mqtt-agent-2 -p 8082:8080 \
            -v "$(pwd)":/app \
            python:3.9-slim \
            bash -c "cd /app && pip install pyyaml paho-mqtt requests && AGENT_PORT=8080 python3 node-agent.py"
            
        docker run -d --name mqtt-agent-3 -p 8083:8080 \
            -v "$(pwd)":/app \
            python:3.9-slim \
            bash -c "cd /app && pip install pyyaml paho-mqtt requests && AGENT_PORT=8080 python3 node-agent.py"
        
        # Wait for Docker agents
        echo "⏳ Waiting for Docker agents to start..."
        sleep 15
        wait_for_service localhost 8081
        wait_for_service localhost 8082
        wait_for_service localhost 8083
        
        # Run orchestrator
        echo "🎯 Running orchestrator..."
        python3 orchestrator.py temp-docker-test.yaml
        
        # Cleanup
        echo "🧹 Cleaning up..."
        kill $MACBOOK_AGENT_PID 2>/dev/null || true
        docker rm -f mqtt-agent-1 mqtt-agent-2 mqtt-agent-3 2>/dev/null || true
        rm -f temp-docker-test.yaml
        ;;
        
    "compose")
        echo "🐳 Running Full Docker Compose Simulation"
        echo "========================================="
        
        # Update simulation config
        sed "s/start_time: .*/start_time: \"$SIMULATION_TIME\"/" docker-compose-test.yaml > temp-compose-test.yaml
        
        # Start Docker Compose
        echo "🚀 Starting Docker Compose services..."
        docker compose -f docker-compose-sim.yml up -d
        
        # Wait for services
        echo "⏳ Waiting for all services to be ready..."
        sleep 20
        
        # Monitor orchestrator logs
        echo "📊 Monitoring simulation (Ctrl+C to stop)..."
        docker logs -f simulation-orchestrator
        
        # Cleanup
        echo "🧹 Cleaning up..."
        docker compose -f docker-compose-sim.yml down
        rm -f temp-compose-test.yaml
        ;;
        
    *)
        echo "❌ Unknown simulation type: $SIMULATION_TYPE"
        echo "Valid types: local, docker, compose"
        exit 1
        ;;
esac

echo "✅ Simulation complete!"