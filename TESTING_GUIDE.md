# Dynamic MQTT Testing Guide

Complete step-by-step instructions for testing Aedes MQTT with configurable number of publishers, subscribers, and messages.

---

## 📋 Quick Example: 2 Publishers, 50 Subscribers, 100 Messages

### Step 1: Generate Dynamic Configuration

```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

# Generate docker-compose.yml with 2 publishers, 50 subscribers, 100 messages each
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
  • Output file:    docker-compose.yml

Next steps:
  1. docker-compose up
  2. Wait for 2 publishers to finish
  3. python3 analyze_logs.py logs/pub1.jsonl
```

### Step 2: Clean Up Previous Logs (Optional)

```bash
# Remove old logs to start fresh
rm -rf logs/*
mkdir -p logs

# Or just keep them for comparison
```

### Step 3: Start the Test

```bash
# Start all containers (broker + 2 publishers + 50 subscribers)
docker-compose up

# In another terminal, monitor progress:
watch -n 1 'ls -lh logs/ | tail -20'
```

**What's happening:**
- **1 Broker** listens on port 1883
- **2 Publishers** each publish 100 messages to `test/pub1/data` and `test/pub2/data`
- **50 Subscribers** each listen to `test/+/data` (all publisher topics)
- Each service logs to its own file in `logs/` directory

### Step 4: Wait for Completion

The test completes when:
- All publishers have sent their 100 messages each
- Containers auto-shutdown (publisher services exit after publishing)
- All logs are written to disk

**Estimated time:** ~2-3 minutes (100 messages × 1 second interval + overhead)

### Step 5: Stop and Verify

```bash
# Stop all containers gracefully
docker-compose down

# List generated log files
ls -lh logs/

# Expected output:
# broker.jsonl          - Broker events
# pub1.jsonl            - Publisher 1 events
# pub2.jsonl            - Publisher 2 events
# sub1.jsonl to sub50.jsonl - All subscriber events
```

### Step 6: Analyze Results

#### Option A: Quick Analysis with Python

```bash
# Analyze publisher 1 logs
python3 analyze_logs.py logs/pub1.jsonl

# Analyze broker logs
python3 analyze_logs.py logs/broker.jsonl

# Analyze subscriber 1 logs
python3 analyze_logs.py logs/sub1.jsonl
```

**Output includes:**
- Message counts
- Message rates (messages/second)
- Memory usage statistics
- Performance graphs (PNG files)

#### Option B: Convert to CSV for Excel/MATLAB

```bash
# Convert all publisher logs to CSV
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
python3 logs_to_csv.py logs/pub2.jsonl logs/pub2.csv

# Convert broker logs
python3 logs_to_csv.py logs/broker.jsonl logs/broker.csv

# Convert all subscriber logs
for i in {1..50}; do
  python3 logs_to_csv.py logs/sub${i}.jsonl logs/sub${i}.csv
done
```

#### Option C: Custom Python Analysis

```python
import json
import pandas as pd
from pathlib import Path
import glob

# Load all publisher logs
pub_files = sorted(glob.glob('logs/pub*.jsonl'))
all_pubs = []

for pub_file in pub_files:
    logs = [json.loads(line) for line in open(pub_file)]
    df = pd.DataFrame(logs)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    all_pubs.append(df)

# Combine all publisher data
pub_df = pd.concat(all_pubs, ignore_index=True)

# Load all subscriber logs
sub_files = sorted(glob.glob('logs/sub*.jsonl'))
all_subs = []

for sub_file in sub_files:
    logs = [json.loads(line) for line in open(sub_file)]
    df = pd.DataFrame(logs)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    all_subs.append(df)

sub_df = pd.concat(all_subs, ignore_index=True)

# Analysis
print(f"Publishers: {len(pub_files)}")
print(f"Subscribers: {len(sub_files)}")
print(f"Total messages published: {len(pub_df[pub_df['type'] == 'PUBLISH'])}")
print(f"Total messages received: {len(sub_df[sub_df['type'] == 'RECEIVE'])}")
print(f"Message loss: {len(pub_df[pub_df['type'] == 'PUBLISH']) - len(sub_df[sub_df['type'] == 'RECEIVE'])} messages")

# Throughput analysis
pub_publish = pub_df[pub_df['type'] == 'PUBLISH'].copy()
pub_publish['timestamp'] = pd.to_datetime(pub_publish['timestamp'])
pub_publish = pub_publish.sort_values('timestamp')

# Messages per second
time_diff = (pub_publish['timestamp'].max() - pub_publish['timestamp'].min()).total_seconds()
throughput = len(pub_publish) / time_diff if time_diff > 0 else 0
print(f"Throughput: {throughput:.2f} messages/second")

# Memory analysis
pub_memory = pub_df[pub_df['type'] == 'MEMORY']
if len(pub_memory) > 0:
    print(f"Average publisher memory: {pub_memory['data'].apply(lambda x: x.get('used_mb', 0)).mean():.2f} MB")
```

#### Option D: Excel Analysis

```
1. Open Excel
2. Data → Get & Transform → New Query → From File → CSV
3. Select logs/pub1.csv
4. Create pivot table:
   - Rows: type
   - Values: Count
5. Create charts for visualization
```

---

## 🎛️ Generate Custom Configurations

### Common Test Scenarios

#### Scenario 1: Light Load Test
```bash
python3 generate_compose.py --publishers 1 --subscribers 10 --messages 50 --interval 2000
```
- Good for: Testing basic functionality
- Duration: ~2 minutes
- Resource usage: Minimal

#### Scenario 2: Medium Load Test  
```bash
python3 generate_compose.py --publishers 3 --subscribers 30 --messages 100 --interval 500
```
- Good for: Stress testing
- Duration: ~2 minutes
- Resource usage: Moderate

#### Scenario 3: High Load Test
```bash
python3 generate_compose.py --publishers 5 --subscribers 100 --messages 500 --interval 100
```
- Good for: Performance benchmarking
- Duration: ~3-5 minutes
- Resource usage: High

#### Scenario 4: Your Example (2P/50S/100M)
```bash
python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100 --interval 1000
```
- Good for: Distributed testing
- Duration: ~2-3 minutes
- Total messages: 200

#### Scenario 5: Extreme Load
```bash
python3 generate_compose.py --publishers 10 --subscribers 200 --messages 1000 --interval 50
```
- Good for: Maximum stress testing
- Duration: ~1 minute
- Total messages: 10,000
- ⚠️ **Requires significant system resources**

### Parameter Breakdown

```bash
python3 generate_compose.py \
  --publishers 2      # Number of publisher services
  --subscribers 50    # Number of subscriber services
  --messages 100      # Messages per publisher
  --interval 1000     # Milliseconds between messages
  --output docker-compose.yml  # Output filename
```

**Parameters:**
- `--publishers` / `-p`: 1-10+ (more publishers = more published messages)
- `--subscribers` / `-s`: 1-500+ (more subscribers = more connected clients)
- `--messages` / `-m`: 1-10,000+ (more messages = longer test duration)
- `--interval` / `-i`: 50-10,000 ms (lower = higher throughput)

---

## 📊 Expected Results

### Resource Usage Examples

#### 2 Publishers, 50 Subscribers, 100 Messages

**Expected metrics:**
```
Total Messages Published:  200
Expected Message Count:    200 × 50 = 10,000 total message deliveries

Typical Results:
  • Memory per container: 30-50 MB
  • Test duration: 2-3 minutes
  • CPU usage: <10% during peak
  • Disk space for logs: 5-10 MB (JSONL format)
```

**Sample Output:**
```json
{
  "timestamp": "2025-11-14T10:30:45.123Z",
  "unix_timestamp": 1731578445123,
  "uptime_ms": 5123,
  "component": "PUB1",
  "type": "PUBLISH",
  "data": {
    "message_number": 50,
    "topic": "test/pub1/data",
    "payload": "{\"publisher\":1,\"message_number\":50,\"timestamp\":\"2025-11-14T10:30:45.000Z\",\"data\":\"Sample data from publisher 1\"}",
    "client_id": "publisher1"
  }
}
```

### Analyzing Latency

```python
import json
import pandas as pd
from datetime import datetime

# Load logs
pub_logs = [json.loads(line) for line in open('logs/pub1.jsonl')]
sub_logs = [json.loads(line) for line in open('logs/sub1.jsonl')]

pub_df = pd.DataFrame(pub_logs)
sub_df = pd.DataFrame(sub_logs)

# Filter to PUBLISH and RECEIVE events
pub_events = pub_df[pub_df['type'] == 'PUBLISH'].copy()
sub_events = sub_df[sub_df['type'] == 'RECEIVE'].copy()

# Convert timestamps
pub_events['timestamp'] = pd.to_datetime(pub_events['timestamp'])
sub_events['timestamp'] = pd.to_datetime(sub_events['timestamp'])

# Calculate latency (rough estimate)
if len(pub_events) > 0 and len(sub_events) > 0:
    pub_start = pub_events['timestamp'].min()
    sub_first = sub_events['timestamp'].min()
    
    latency = (sub_first - pub_start).total_seconds() * 1000
    print(f"End-to-end latency (first message): {latency:.2f} ms")
```

---

## 🔧 Troubleshooting

### Issue: "Port 1883 already in use"

```bash
# Check what's using port 1883
lsof -i :1883

# Kill existing containers
docker-compose down -v

# Remove any stuck containers
docker rm -f aedes-broker mqtt-publisher-* mqtt-subscriber-* 2>/dev/null

# Try again
docker-compose up
```

### Issue: "Logs directory permission denied"

```bash
# Create logs directory with proper permissions
mkdir -p logs
chmod 777 logs

# Or fix existing permissions
chmod 777 logs/*
```

### Issue: "Insufficient memory"

- Reduce subscribers: `--subscribers 25`
- Reduce messages: `--messages 50`
- Increase interval: `--interval 2000`

### Issue: "Containers exit immediately"

```bash
# Check container logs
docker logs aedes-broker
docker logs mqtt-publisher-1
docker logs mqtt-subscriber-1

# Look for connection errors (common: "connection refused")
# Solution: Ensure broker is healthy before publishers/subscribers start
```

### Issue: "Log files are empty"

```bash
# Check if containers actually ran
docker ps -a

# Check for errors
docker logs mqtt-publisher-1

# Verify logger module exists
ls -la lib/logger.js

# Test logger in isolation
node -e "var Logger = require('./lib/logger.js'); var l = new Logger({component: 'TEST'}); l.logInfo('test', {})"
```

---

## 📈 Performance Monitoring

### Real-Time Monitoring

```bash
# Watch log file growth
watch -n 1 'wc -l logs/*.jsonl'

# Monitor memory usage
docker stats

# Monitor CPU usage
docker stats --no-stream
```

### Full Test Workflow

```bash
# Terminal 1: Generate config
python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100

# Terminal 2: Clean logs
rm -rf logs && mkdir -p logs

# Terminal 3: Start services
docker-compose up

# Terminal 4: Monitor in real-time
watch -n 1 'echo "=== LOG FILES ===" && wc -l logs/*.jsonl && echo && echo "=== CONTAINERS ===" && docker ps'

# After all containers finish:
docker-compose down

# Terminal 5: Analyze
python3 analyze_logs.py logs/pub1.jsonl
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
```

---

## 🚀 Advanced Testing

### Comparison Testing

```bash
# Test 1: Light load
python3 generate_compose.py -p 1 -s 10 -m 50
docker-compose up
sleep 60
docker-compose down
mv logs logs_light

# Test 2: Medium load
python3 generate_compose.py -p 3 -s 30 -m 100
docker-compose up
sleep 120
docker-compose down
mv logs logs_medium

# Test 3: Heavy load
python3 generate_compose.py -p 5 -s 100 -m 500
docker-compose up
sleep 180
docker-compose down
mv logs logs_heavy

# Compare results
python3 compare_tests.py logs_light logs_medium logs_heavy
```

### Analyzing Message Distribution

```python
import json
import pandas as pd
from collections import defaultdict

# Load subscriber data
sub_logs = [json.loads(line) for line in open('logs/sub1.jsonl')]
sub_df = pd.DataFrame(sub_logs)

# Filter to RECEIVE events
receives = sub_df[sub_df['type'] == 'RECEIVE']

# Count messages per publisher
topics_received = defaultdict(int)
for idx, row in receives.iterrows():
    topic = row['data'].get('topic', 'unknown')
    topics_received[topic] += 1

print("Messages received by topic:")
for topic, count in sorted(topics_received.items()):
    print(f"  {topic}: {count} messages")
```

---

## 📝 Summary

**Your test:** 2 Publishers → 1 Broker → 50 Subscribers (100 messages each)

**Commands:**
```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100
docker-compose up              # Wait ~2-3 minutes
docker-compose down
python3 analyze_logs.py logs/pub1.jsonl
```

**Expected outcome:**
- 200 total messages published
- 10,000 messages delivered (200 × 50 subscribers)
- Latency: 50-200ms
- Memory usage: 30-50 MB per container
- Test duration: 2-3 minutes
