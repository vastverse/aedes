#!/bin/bash

# Quick Setup Script for Simulation Orchestrator
# Installs dependencies and prepares for distributed MQTT simulation

echo "🎯 Setting up Distributed MQTT Simulation Orchestrator"
echo "=================================================="

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Install Python dependencies
echo ""
echo "📦 Installing Python dependencies..."
pip3 install --user pyyaml paho-mqtt requests asyncio

# Make scripts executable
chmod +x orchestrator.py node-agent.py

# Create directories
mkdir -p results logs

echo ""
echo "🔧 Configuration Setup"
echo "======================"

echo "1. Edit example-simulation.yaml:"
echo "   - Update node IP addresses"
echo "   - Set your broker host"
echo "   - Adjust start time"
echo ""
echo "2. Deploy node-agent.py to each participant:"
echo "   - Raspberry Pis"
echo "   - Docker containers" 
echo "   - VMs"
echo ""
echo "3. Run simulation:"
echo "   python3 orchestrator.py example-simulation.yaml"

echo ""
echo "🎯 Quick Test (Local)"
echo "==================="
echo "To test locally with multiple processes:"
echo ""
echo "# Terminal 1 - Start broker"
echo "node ../experiments/normal/broker.js"
echo ""
echo "# Terminal 2 - Start local agent"
echo "AGENT_PORT=8080 python3 node-agent.py"
echo ""
echo "# Terminal 3 - Run orchestrator with local config"
echo "python3 orchestrator.py local-test.yaml"

# Create local test config
cat << 'EOF' > local-test.yaml
simulation:
  name: "Local Test Simulation"
  start_time: "2025-12-13T01:00:00Z"  # Set to near future
  duration: "2m"

broker:
  host: "localhost"
  port: 1883

nodes:
  - id: "local-test"
    ip: "localhost"
    role: "mixed"
    config:
      publishers: 1
      subscribers: 2
      message_count: 60
      interval_ms: 1000
      topic: "test/local"

time_sync:
  method: "coordinator"
  precision: "100ms"
EOF

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next Steps:"
echo "1. Test locally with local-test.yaml"
echo "2. Configure real nodes in example-simulation.yaml"  
echo "3. Deploy agents to remote nodes"
echo "4. Run distributed simulation"
echo ""
echo "🔗 Files created:"
echo "- orchestrator.py       (Main control script)"
echo "- node-agent.py         (Runs on each node)"
echo "- example-simulation.yaml (Template config)"
echo "- local-test.yaml       (Local testing)"
echo ""
echo "Happy simulating! 🚀"