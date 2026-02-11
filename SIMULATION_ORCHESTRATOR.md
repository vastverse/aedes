# Distributed MQTT Simulation Orchestrator

A framework for running time-synchronized MQTT simulations across multiple nodes (Docker containers, Raspberry Pis, VMs, etc.).

## 🎯 Architecture Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Control Node   │    │   Broker Node    │    │  Client Nodes   │
│  (Orchestrator) │◄──►│ (MQTT Broker)    │◄──►│ (Publishers/    │
│                 │    │                  │    │  Subscribers)   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────── NTP Time Sync ──────────────────────┘
```

## 🕒 Time Synchronization Strategy

### Option 1: NTP Synchronization (Recommended)
All nodes sync to same NTP server for precise timing.

### Option 2: Coordinator-Based Sync
Control node broadcasts start signals to all participants.

### Option 3: Blockchain-Style Consensus
Nodes agree on start time through distributed consensus.

## 📋 Implementation Plan

### 1. Simulation Definition File
```yaml
# simulation.yaml
simulation:
  name: "MQTT Load Test Scenario 1"
  start_time: "2025-12-13T02:00:00Z"  # UTC time
  duration: "10m"
  
broker:
  host: "192.168.1.100"  # Main MQTT broker
  port: 1883
  
nodes:
  - id: "pi-1"
    ip: "192.168.1.101"
    role: "publisher"
    config:
      message_count: 1000
      interval_ms: 100
      topic: "sensor/temperature"
      
  - id: "pi-2"  
    ip: "192.168.1.102"
    role: "subscriber"
    config:
      topics: ["sensor/+", "alerts/#"]
      
  - id: "docker-cluster"
    ip: "192.168.1.103"
    role: "mixed"
    config:
      publishers: 5
      subscribers: 10
      
time_sync:
  method: "ntp"
  server: "pool.ntp.org"
  precision: "100ms"
```

### 2. Control Scripts Structure
```
simulation-orchestrator/
├── orchestrator.py          # Main control script
├── node-agent.py           # Runs on each node
├── time-sync.py            # Time synchronization utility
├── simulation.yaml         # Simulation definition
├── docker-compose.sim.yml  # Docker node configs
└── deploy/
    ├── raspberry-pi/       # RPi deployment scripts
    ├── docker/            # Container deployment
    └── vm/                # VM deployment scripts
```

## 🚀 Quick Implementation

Would you like me to create:

1. **Orchestrator Script** - Central control that manages the simulation
2. **Node Agent** - Lightweight agent that runs on each node (Pi, Docker, VM)
3. **Time Sync Utility** - Ensures all nodes are synchronized
4. **Simulation Config** - YAML file defining the test scenario
5. **Deploy Scripts** - Automated deployment to different node types

## 💡 Key Features to Implement

### Time Synchronization
- NTP client on all nodes
- Drift detection and correction
- Precision timing for coordinated starts

### Orchestration
- Remote deployment capabilities
- Health checks for all nodes
- Real-time monitoring dashboard
- Automated result collection

### Node Types
- **Raspberry Pi** - Physical IoT device simulation
- **Docker Containers** - Scalable cloud simulation
- **VMs** - Distributed geographic simulation
- **Local Processes** - Development testing

### Simulation Scenarios
- **Load Testing** - High volume pub/sub
- **Failover Testing** - Node failures and recovery
- **Geographic Distribution** - Cross-region latency
- **IoT Simulation** - Sensor data patterns

## 🔧 Technical Implementation

### Control Node (Orchestrator)
```python
class SimulationOrchestrator:
    def __init__(self, config_file):
        self.config = load_yaml(config_file)
        self.nodes = []
        
    def deploy_nodes(self):
        # Deploy agents to all configured nodes
        
    def sync_time(self):
        # Ensure all nodes are time-synchronized
        
    def start_simulation(self):
        # Coordinated start at specified time
        
    def monitor_progress(self):
        # Real-time monitoring and logging
        
    def collect_results(self):
        # Gather logs and metrics from all nodes
```

### Node Agent
```python
class NodeAgent:
    def __init__(self, node_id, role):
        self.node_id = node_id
        self.role = role  # publisher, subscriber, broker
        
    def sync_clock(self):
        # Synchronize with NTP or orchestrator
        
    def wait_for_start_signal(self):
        # Wait until exact start time
        
    def execute_role(self):
        # Run publisher, subscriber, or broker logic
        
    def report_status(self):
        # Send metrics back to orchestrator
```

## 📊 Monitoring & Results

### Real-time Dashboard
- Node status and health
- Message throughput graphs  
- Network latency heatmap
- Error rates and alerts

### Result Collection
- Automated log aggregation
- Performance metrics analysis
- Generate comparison reports
- Export to CSV/JSON formats

## 🎯 Next Steps

Which component would you like me to start with?

1. **Basic Orchestrator** - Central control script
2. **Time Sync Utility** - NTP-based synchronization  
3. **Node Agent** - Lightweight participant script
4. **Simulation Config** - YAML-based scenario definition
5. **Raspberry Pi Deploy** - Scripts for Pi deployment

This will give you a powerful framework for running coordinated MQTT simulations across your distributed infrastructure!