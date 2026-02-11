# MacBook + Docker Setup for MQTT Simulation

Yes! You can absolutely use your MacBook and Docker containers for initial testing. Here are several approaches:

## 🍎 **MacBook-Only Setup Options**

### **Option 1: MacBook Host + Docker Containers**
```yaml
# macbook-docker-simulation.yaml
simulation:
  name: "MacBook Docker Test"
  start_time: "2025-12-12T20:30:00Z"  # Set to near future
  duration: "5m"

broker:
  host: "host.docker.internal"  # MacBook host from Docker perspective
  port: 1883

nodes:
  # MacBook host process
  - id: "macbook-host"
    ip: "localhost" 
    role: "publisher"
    config:
      message_count: 100
      interval_ms: 1000
      topic: "test/macbook"
      
  # Docker container 1
  - id: "docker-container-1"
    ip: "172.17.0.2"     # Docker container IP
    role: "subscriber"
    config:
      topics: ["test/+"]
      
  # Docker container 2  
  - id: "docker-container-2"
    ip: "172.17.0.3"     # Docker container IP
    role: "mixed"
    config:
      publishers: 2
      subscribers: 3
      message_count: 50
      interval_ms: 2000

time_sync:
  method: "coordinator"  # Easier for local testing
  precision: "100ms"
```

### **Option 2: All Docker Containers**
```yaml
# all-docker-simulation.yaml
simulation:
  name: "All Docker Container Test"
  start_time: "2025-12-12T20:35:00Z" 
  duration: "3m"

broker:
  host: "mqtt-broker"    # Docker service name
  port: 1883

nodes:
  - id: "publisher-1"
    ip: "publisher-1"    # Docker service name
    role: "publisher"
    
  - id: "subscriber-1" 
    ip: "subscriber-1"   # Docker service name
    role: "subscriber"
    
  - id: "mixed-clients"
    ip: "mixed-clients"  # Docker service name
    role: "mixed"

time_sync:
  method: "coordinator"
```

### **Option 3: MacBook Multi-Process (Simplest)**
```yaml
# macbook-local-simulation.yaml
simulation:
  name: "MacBook Local Processes"
  start_time: "2025-12-12T20:25:00Z"
  duration: "2m"

broker:
  host: "localhost"
  port: 1883

nodes:
  - id: "process-1"
    ip: "localhost"      # All same machine
    role: "publisher"
    
  - id: "process-2"
    ip: "127.0.0.1"      # Different IP representation 
    role: "subscriber"
    
  - id: "process-3"
    ip: "localhost"
    role: "mixed"

time_sync:
  method: "coordinator"
```

## 🚀 **Quick MacBook Test Setup**

### **Step 1: Get your MacBook IP**
```bash
# Get MacBook's local network IP
ifconfig | grep "inet " | grep -v 127.0.0.1 | head -1 | awk '{print $2}'

# Example output: 192.168.1.105
```

### **Step 2: Create MacBook-specific config**
```bash
cd simulation-orchestrator

# Create config with your actual MacBook IP
cat << EOF > macbook-test.yaml
simulation:
  name: "MacBook + Docker Test"
  start_time: "$(date -u -v+2M '+%Y-%m-%dT%H:%M:%SZ')"  # 2 minutes from now
  duration: "3m"

broker:
  host: "$(ifconfig | grep "inet " | grep -v 127.0.0.1 | head -1 | awk '{print $2}')"
  port: 1883

nodes:
  # MacBook host
  - id: "macbook-publisher"
    ip: "$(ifconfig | grep "inet " | grep -v 127.0.0.1 | head -1 | awk '{print $2}')"
    role: "publisher"
    config:
      message_count: 60
      interval_ms: 1000
      topic: "test/macbook"
      
  # Docker container (we'll start this separately)
  - id: "docker-subscriber"
    ip: "$(docker network inspect bridge | jq -r '.[0].IPAM.Config[0].Gateway')"
    role: "subscriber"
    config:
      topics: ["test/+"]

time_sync:
  method: "coordinator"
  precision: "100ms"
EOF
```

### **Step 3: Run MacBook + Docker test**

**Terminal 1: Start broker on MacBook**
```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
node experiments/normal/broker.js
```

**Terminal 2: Start MacBook agent**
```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes/simulation-orchestrator
AGENT_PORT=8080 python3 node-agent.py
```

**Terminal 3: Start Docker agent**
```bash
# Create Docker container with agent
docker run -d \
  --name mqtt-test-agent \
  -p 8081:8080 \
  -v $(pwd):/app \
  python:3.9-slim \
  bash -c "cd /app && pip install pyyaml paho-mqtt requests && AGENT_PORT=8080 python3 node-agent.py"
```

**Terminal 4: Run orchestrator**
```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes/simulation-orchestrator
python3 orchestrator.py macbook-test.yaml
```

## 🐳 **Docker Compose Approach (Even Easier)**

Create `docker-compose.sim.yml`:
```yaml
version: '3.8'

services:
  mqtt-broker:
    image: node:18-alpine
    ports:
      - "1883:1883"
    volumes:
      - ../experiments/normal:/app
    working_dir: /app
    command: node broker.js
    networks:
      sim-network:
        ipv4_address: 172.20.0.10

  publisher-agent:
    image: python:3.9-slim
    ports:
      - "8080:8080"
    volumes:
      - .:/app
    working_dir: /app
    command: bash -c "pip install pyyaml paho-mqtt requests && AGENT_PORT=8080 python3 node-agent.py"
    networks:
      sim-network:
        ipv4_address: 172.20.0.20
        
  subscriber-agent:
    image: python:3.9-slim
    ports:
      - "8081:8080" 
    volumes:
      - .:/app
    working_dir: /app
    command: bash -c "pip install pyyaml paho-mqtt requests && AGENT_PORT=8080 python3 node-agent.py"
    networks:
      sim-network:
        ipv4_address: 172.20.0.21

networks:
  sim-network:
    ipam:
      config:
        - subnet: 172.20.0.0/16
```

**Then run:**
```bash
# Start all containers
docker compose -f docker-compose.sim.yml up -d

# Run simulation with fixed IPs
python3 orchestrator.py docker-compose-simulation.yaml
```

## ✅ **MacBook Advantages for Testing**

1. **Everything local** - No network issues
2. **Fast iteration** - Quick restarts
3. **Easy debugging** - All logs accessible
4. **Resource control** - Manage CPU/memory
5. **No deployment complexity** - Everything on one machine

## 🎯 **Progression Path**

1. **Start**: MacBook-only (localhost)
2. **Test**: MacBook + Docker containers  
3. **Expand**: MacBook + Raspberry Pi
4. **Scale**: MacBook + Azure VMs + Docker + Pis

Your MacBook is perfect for initial development and testing! 🚀