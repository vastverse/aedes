# Dynamic MQTT Testing - Complete Instructions

## 🎯 Your Test Configuration

**Goal**: Run MQTT test with 2 publishers, 50 subscribers, 100 messages

```
┌─────────────────────────────────────────────────────┐
│  Total Messages: 200 (2 pubs × 100 messages)         │
│  Total Deliveries: 10,000 (200 × 50 subs)            │
│  Test Duration: ~2-3 minutes                         │
│  Data Format: JSON logs → CSV/Analysis              │
└─────────────────────────────────────────────────────┘
```

---

## ⚠️ Current Status: Prerequisites Missing

You're getting these errors:
```
✗ docker: command not found
✗ ModuleNotFoundError: No module named 'pandas'
```

**Fix time**: ~10 minutes

---

## 🚀 Installation (Choose One Method)

### METHOD 1: Automatic Setup (Easiest)

```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
./setup-environment.sh
```

This script will:
- ✓ Check if Docker is installed
- ✓ Install Docker if needed
- ✓ Check if Python packages are installed
- ✓ Install pandas, matplotlib, numpy

### METHOD 2: Manual Setup

#### Step 1: Install Homebrew
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

#### Step 2: Install Docker
```bash
brew install --cask docker

# Then open Docker Desktop
open /Applications/Docker.app

# Wait 30 seconds, then verify
docker ps
```

#### Step 3: Install Python Packages
```bash
python3 -m pip install pandas matplotlib numpy
```

#### Step 4: Verify Installation
```bash
docker --version
python3 --version
python3 -c "import pandas; print('OK')"
```

---

## 📝 Run Your Test (7 Steps)

### Step 1: Navigate to Project

```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
```

### Step 2: Generate Configuration

Creates `docker-compose.yml` with your test parameters:

```bash
python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100
```

**Output:**
```
✓ Generated docker-compose.yml
  • Publishers:     2
  • Subscribers:    50
  • Messages/pub:   100
  • Interval:       1000ms
  • Total messages: 200
```

### Step 3: Clean Old Logs (Optional)

```bash
rm -rf logs && mkdir -p logs
```

### Step 4: Start Test

```bash
docker-compose up
```

**What to expect:**
- Containers starting
- JSON logs appearing in terminal
- "Publisher X completed" messages after ~100 seconds
- Automatic container shutdown when done

**Duration**: ~2-3 minutes

**To stop manually**: Press `Ctrl+C` or in another terminal run `docker-compose down`

### Step 5: Verify Log Files

```bash
ls -lh logs/
```

**Expected:**
```
broker.jsonl       (500+ KB)
pub1.jsonl         (200+ KB)
pub2.jsonl         (200+ KB)
sub1.jsonl to sub50.jsonl  (each ~100 KB)
```

### Step 6: Analyze Results

**Quick analysis with graphs:**
```bash
python3 analyze_logs.py logs/pub1.jsonl
```

**Convert to CSV for Excel/MATLAB:**
```bash
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
python3 logs_to_csv.py logs/broker.jsonl logs/broker.csv
```

**Analyze all at once:**
```bash
for f in logs/*.jsonl; do
  python3 logs_to_csv.py "$f" "${f%.jsonl}.csv"
done
```

### Step 7: Open Results

- **Excel**: Open `logs/pub1.csv` in Excel
- **MATLAB**: `T = readtable('logs/pub1.csv')`
- **Python**: See custom analysis examples below

---

## 📊 Custom Analysis Examples

### Python - Analyze Publisher Output

```python
import json
import pandas as pd

# Load logs
logs = [json.loads(line) for line in open('logs/pub1.jsonl')]
df = pd.DataFrame(logs)

# Filter to published messages
published = df[df['type'] == 'PUBLISH']
print(f"Total messages: {len(published)}")

# Group by second
df['timestamp'] = pd.to_datetime(df['timestamp'])
messages_per_sec = published.groupby(df['timestamp'].dt.floor('S')).size()
print(f"Throughput: {messages_per_sec.mean():.2f} msg/sec")

# Memory analysis
memory = df[df['type'] == 'MEMORY']
print(f"Avg memory: {memory['data'].apply(lambda x: x.get('used_mb', 0)).mean():.2f} MB")
```

### Python - Compare Publisher vs Subscriber

```python
import json
import pandas as pd

pub = pd.DataFrame([json.loads(line) for line in open('logs/pub1.jsonl')])
sub = pd.DataFrame([json.loads(line) for line in open('logs/sub1.jsonl')])

pub_msgs = len(pub[pub['type'] == 'PUBLISH'])
sub_msgs = len(sub[sub['type'] == 'RECEIVE'])

print(f"Published: {pub_msgs}")
print(f"Received by sub1: {sub_msgs}")
print(f"Loss: {pub_msgs - sub_msgs}")
```

### MATLAB - Load and Plot

```matlab
% Load CSV
T = readtable('logs/pub1.csv');

% Memory analysis
memory_data = T(strcmp(T.type, 'MEMORY'), :);
figure;
plot(1:height(memory_data), memory_data.used_mb);
title('Memory Usage Over Time');
xlabel('Sample');
ylabel('Memory (MB)');

% Message throughput
publish_data = T(strcmp(T.type, 'PUBLISH'), :);
figure;
histogram(publish_data.message_number);
title('Message Distribution');
```

---

## 🎛️ Other Test Scenarios

Try different configurations:

```bash
# Light test (1 minute)
python3 generate_compose.py -p 1 -s 10 -m 50
docker-compose up

# Medium test (2 minutes)
python3 generate_compose.py -p 3 -s 30 -m 100
docker-compose up

# Heavy test (3-5 minutes)
python3 generate_compose.py -p 5 -s 100 -m 500
docker-compose up

# Extreme test (1 minute, high throughput)
python3 generate_compose.py -p 10 -s 200 -m 1000 -i 50
docker-compose up
```

---

## 🔍 Real-Time Monitoring

While test is running, open another terminal:

```bash
# Watch log file growth
watch -n 1 'wc -l logs/*.jsonl'

# Check container status
docker ps

# Monitor memory/CPU
docker stats

# Check specific container logs
docker logs mqtt-publisher-1
docker logs mqtt-subscriber-1
```

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| `docker: command not found` | `brew install --cask docker && open /Applications/Docker.app` |
| `ModuleNotFoundError: pandas` | `python3 -m pip install pandas matplotlib numpy` |
| Docker daemon not running | `open /Applications/Docker.app` then wait 30 sec |
| Port 1883 in use | `docker-compose down -v` |
| Permission denied | `chmod +x setup-environment.sh generate_compose.py test-mqtt.sh` |
| Empty logs | `docker logs mqtt-publisher-1` |
| Test too slow | Reduce `--interval` (default 1000ms) |
| Out of memory | Reduce `--subscribers` or `--messages` |

---

## ✅ Quick Checklist

Before you start, verify you have:

```bash
docker --version          # Should work
python3 --version         # Should show 3.x
python3 -c "import pandas"  # Should work without error
ls generate_compose.py    # Should exist
ls lib/logger.js          # Should exist
```

---

## 📚 Documentation

| File | Purpose |
|------|---------|
| `INSTALLATION.md` | Detailed installation guide |
| `INSTALLATION_QUICK.sh` | Quick installation commands |
| `STEP_BY_STEP.md` | Detailed step-by-step guide |
| `QUICK_START_TESTING.md` | Quick reference card |
| `TESTING_GUIDE.md` | Complete guide with examples |
| `TESTING_QUICKREF.txt` | Quick reference (text format) |
| `README_LOGGING.md` | Logging system documentation |
| `SAMPLE_LOGS.md` | Example log outputs |

---

## 🚀 TL;DR (Just Run These)

```bash
# Setup (one time)
./setup-environment.sh

# Navigate
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

# Generate
python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100

# Run (~2-3 minutes)
docker-compose up

# Analyze
python3 analyze_logs.py logs/pub1.jsonl
```

---

## 📈 Expected Results

```
✓ Total messages published:    200
✓ Total deliveries (200 × 50): 10,000
✓ Test duration:                2-3 minutes
✓ Memory per container:         30-50 MB
✓ Latency:                      50-200 ms
✓ Log file size:                5-10 MB
✓ Format:                       JSON/CSV ready for analysis
```

---

## 💡 Next Steps

1. **Install**: Run `./setup-environment.sh` or follow manual steps
2. **Generate**: `python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100`
3. **Run**: `docker-compose up` (wait ~3 min)
4. **Analyze**: `python3 analyze_logs.py logs/pub1.jsonl`
5. **Export**: `python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv`
6. **Process**: Open in Excel, MATLAB, Python, or R

---

**Ready?** Start with:
```bash
./setup-environment.sh
```
