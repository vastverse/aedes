# MQTT Broker Experiments

This directory contains organized experiments comparing Normal MQTT vs Spatial MQTT with VAST.js location-based filtering.

## 🎯 Quick Start

### Run Tests from Root Directory
```bash
# Terminal 1 - Normal MQTT Test
./run-normal-test.sh

# Terminal 2 - Spatial MQTT Test  
./run-spatial-test.sh

# Download and analyze results
./download-and-analyze.sh
```

### Run Tests from Experiment Directories
```bash
# Normal MQTT
cd experiments/normal/scripts
./run-normal-test.sh

# Spatial MQTT
cd experiments/spatial/scripts  
./run-spatial-test.sh
```

## 📁 Directory Structure

### `normal/` - Standard MQTT Broker
```
normal/
├── broker.js                           # Standard MQTT broker (no VAST)
├── configs/
│   └── docker-compose.test-normal.yml  # Test: 1 pub + 10 subs
├── dockerfiles/
│   ├── Dockerfile.test-publisher        # Normal MQTT publisher
│   └── Dockerfile.test-subscriber       # Normal MQTT subscriber
├── scripts/
│   ├── run-normal-test.sh              # Execute test
│   ├── test-publisher.js               # Publisher client
│   └── test-subscriber.js              # Subscriber client
└── logs/                               # Test results
```

### `spatial/` - Spatial MQTT with VAST.js
```
spatial/
├── broker-spatial.js                    # VAST-enabled MQTT broker
├── configs/
│   └── docker-compose.test-spatial.yml  # Spatial test config
├── dockerfiles/
│   ├── Dockerfile.spatial-publisher     # Spatial publisher
│   └── Dockerfile.spatial-subscriber    # Spatial subscriber
├── scripts/
│   ├── run-spatial-test.sh             # Execute spatial test
│   ├── spatial-publisher.js            # Location-aware publisher
│   └── spatial-subscriber.js           # Location-aware subscriber
└── logs/                               # Spatial test results
```

### `shared/` - Common Tools & Analysis
```
shared/
├── analysis/
│   ├── analyze_logs.py          # Performance analysis
│   ├── compare_performance.py   # Normal vs Spatial comparison
│   └── logs_to_csv.py          # Export to CSV
├── docs/
│   ├── TEST_INSTRUCTIONS.md     # Detailed test guide
│   ├── TWO_VM_ARCHITECTURE.md   # VM setup
│   └── LOG_ANALYSIS.md          # Log analysis guide
├── scripts/
│   └── download-and-analyze.sh  # Auto download & analyze
└── logs/                        # Combined results
```

## 🏗️ Architecture

### Normal MQTT (VM1: 4.221.224.138)
- **Single broker process** on port 1883
- All 10 subscribers receive all 100 messages = **1000 total receives**
- Traditional pub/sub - no filtering

### Spatial MQTT (VM2: 102.37.63.42)  
- **Broker + VAST Matcher gateway** on ports 1883 (MQTT) + 37777 (VAST)
- Publisher at (50,50) radius 10 → subscribers within range receive messages
- **Fewer receives** due to spatial filtering = reduced network traffic

## 🧪 Test Configuration

### Normal MQTT Test
- **Publisher**: Sends 100 messages to topic `test/topic`
- **Subscribers**: 10 clients subscribe to `test/topic`
- **Expected**: 1000 total message deliveries (100 × 10)

### Spatial MQTT Test  
- **Publisher**: Position (50,50), radius 10, sends 100 spatial messages
- **Subscribers**: Various positions with radius 50
- **Expected**: Only subscribers within spatial range receive messages
- **Spatial filtering**: Demonstrates location-based message routing

## 📊 Analysis & Results

### Individual Broker Analysis
```bash
# Analyze specific broker performance
python3 experiments/shared/analysis/analyze_logs.py logs/normal-test.jsonl
python3 experiments/shared/analysis/analyze_logs.py logs/spatial-test.jsonl
```

### Side-by-Side Comparison
```bash
# Compare normal vs spatial performance
python3 experiments/shared/analysis/compare_performance.py \
    logs/normal-test.jsonl \
    logs/spatial-test.jsonl
```

### Expected Results
- **Normal MQTT**: ~1000 message receives (100% delivery to all subscribers)
- **Spatial MQTT**: <1000 message receives (spatial filtering reduces unnecessary traffic)
- **Performance**: Spatial filtering efficiency vs normal broadcast

## 🚀 Running Your First Test

1. **Start both tests** (separate terminals):
   ```bash
   ./run-normal-test.sh     # Terminal 1
   ./run-spatial-test.sh    # Terminal 2
   ```

2. **Wait for completion** (~110 seconds):
   - Publisher sends 100 messages (1/second)
   - Publisher auto-exits when complete
   - Press Ctrl+C to stop subscribers

3. **Download and analyze**:
   ```bash
   ./download-and-analyze.sh
   ```

4. **View results**:
   - Throughput graphs: `*_throughput.png`
   - Detailed comparison in terminal output
   - Raw logs in `experiments/shared/logs/`

## 🔧 Customizing Tests

### Modify Test Parameters
Edit docker-compose files in `configs/`:
- `MESSAGE_COUNT`: Number of messages to publish
- `PUBLISH_INTERVAL`: Milliseconds between messages
- Subscriber locations (spatial only)

### Add New Test Scenarios
1. Create new docker-compose file in `configs/`
2. Modify test scripts to use new configuration
3. Run and analyze results

## 📋 Troubleshooting

### Clients Not Connecting?
```bash
# Check broker status
ssh azureuser@4.221.224.138 "docker ps | grep aedes"
ssh azureuser@102.37.63.42 "docker ps | grep aedes"

# Test connectivity
ping 4.221.224.138
ping 102.37.63.42
```

### Build Issues?
```bash
# Rebuild images
docker compose -f experiments/normal/configs/docker-compose.test-normal.yml build --no-cache
docker compose -f experiments/spatial/configs/docker-compose.test-spatial.yml build --no-cache
```

### SSH Authentication Issues?
Make sure to use `azureuser` username:
```bash
ssh -i ~/.ssh/id_rsa azureuser@4.221.224.138
```

## 🎯 Next Steps

1. **Run baseline tests** to verify setup
2. **Experiment** with different spatial configurations
3. **Analyze performance** differences
4. **Scale up** subscriber counts for load testing
5. **Compare** spatial filtering effectiveness

Happy experimenting! 🧪✨