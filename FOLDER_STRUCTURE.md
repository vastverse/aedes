# MQTT Broker Experiments - Clean Folder Structure

## 📁 Folder Organization

### `experiments/normal/` - Standard MQTT Broker
```
experiments/normal/
├── broker.js                    # Normal MQTT broker (no VAST)
├── configs/
│   └── docker-compose.test-normal.yml  # Test configuration
├── dockerfiles/
│   ├── Dockerfile.test-publisher        # Normal publisher image
│   └── Dockerfile.test-subscriber       # Normal subscriber image  
├── scripts/
│   ├── run-normal-test.sh              # Execute normal tests
│   ├── test-publisher.js               # Normal MQTT publisher
│   └── test-subscriber.js              # Normal MQTT subscriber
└── logs/                               # Normal test results
```

### `experiments/spatial/` - Spatial MQTT Broker with VAST.js  
```
experiments/spatial/
├── broker-spatial.js             # Spatial MQTT broker with VAST
├── configs/
│   └── docker-compose.test-spatial.yml  # Spatial test configuration
├── dockerfiles/
│   ├── Dockerfile.spatial-publisher      # Spatial publisher image
│   └── Dockerfile.spatial-subscriber     # Spatial subscriber image
├── scripts/
│   ├── run-spatial-test.sh              # Execute spatial tests
│   ├── spatial-publisher.js             # Spatial MQTT publisher  
│   └── spatial-subscriber.js            # Spatial MQTT subscriber
└── logs/                                # Spatial test results
```

### `experiments/shared/` - Common Tools & Analysis
```
experiments/shared/
├── analysis/
│   ├── analyze_logs.py          # Performance analysis script
│   ├── compare_performance.py   # Compare normal vs spatial
│   └── logs_to_csv.py          # Convert logs to CSV
├── docs/
│   ├── TEST_INSTRUCTIONS.md     # How to run tests
│   ├── TWO_VM_ARCHITECTURE.md   # VM setup guide
│   └── LOG_ANALYSIS.md          # Log analysis guide
├── scripts/
│   └── download-and-analyze.sh  # Download logs & analyze
└── logs/                        # Combined test results
```

## 🚀 How to Run Tests

### Normal MQTT Test
```bash
# From root directory
./run-normal-test.sh

# Or from experiment directory
cd experiments/normal/scripts
./run-normal-test.sh
```

### Spatial MQTT Test  
```bash
# From root directory
./run-spatial-test.sh

# Or from experiment directory  
cd experiments/spatial/scripts
./run-spatial-test.sh
```

### Download & Compare Results
```bash
# From root directory (uses shared tools)
./download-and-analyze.sh

# Manual comparison
python3 experiments/shared/analysis/compare_performance.py logs/normal.jsonl logs/spatial.jsonl
```

## 📊 Analysis Tools (Shared)

All analysis tools are in `experiments/shared/analysis/`:
- **analyze_logs.py** - Individual broker performance analysis
- **compare_performance.py** - Side-by-side comparison report  
- **logs_to_csv.py** - Export logs to CSV format

## 🔧 Architecture

### Normal MQTT Broker (VM1: 4.221.224.138)
- **One broker process** running `broker.js`
- Standard MQTT pub/sub on port 1883
- All subscribers receive all messages

### Spatial MQTT Broker (VM2: 102.37.63.42)  
- **One broker + VAST Matcher gateway** running `broker-spatial.js`
- MQTT on port 1883 + VAST overlay on port 37777
- Location-based message filtering
- Broker hosts the first VAST Matcher (gateway)

## ✅ Benefits of New Structure

1. **Clear separation** between normal vs spatial experiments
2. **Organized by functionality** (configs, scripts, dockerfiles, logs)
3. **Shared tools** avoid duplication
4. **Easy to run** tests from root or experiment directories
5. **Maintainable** - each experiment is self-contained
6. **Scalable** - easy to add new experiment types

## 🎯 Quick Start

```bash
# Run both tests
./run-normal-test.sh    # Terminal 1
./run-spatial-test.sh   # Terminal 2

# Analyze results
./download-and-analyze.sh
```

All original functionality preserved with better organization! 🎉