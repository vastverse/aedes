# Step-by-Step Testing Instructions

## Your Test: 2 Publishers, 50 Subscribers, 100 Messages

### Prerequisites
- ✅ Docker installed and running
- ✅ Python 3 installed
- ✅ All project files present

### Step 1️⃣: Generate Configuration

This creates a custom `docker-compose.yml` file with:
- 1 Aedes MQTT broker
- 2 publishers (each sends 100 messages)
- 50 subscribers (each listens to all publishers)

```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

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

### Step 2️⃣: Clean Up Old Logs (Optional)

```bash
rm -rf logs && mkdir -p logs
```

This ensures a clean slate. If you want to keep previous logs:
```bash
mv logs logs_backup_$(date +%s)
mkdir -p logs
```

### Step 3️⃣: Start the Test

```bash
docker-compose up
```

**What's happening:**
- Docker builds/pulls images
- 1 Broker container starts and listens on port 1883
- 2 Publisher containers start and begin publishing
- 50 Subscriber containers start and begin listening
- Each container writes JSON logs to `logs/{component}.jsonl`

**Expected output in terminal:**
```
broker             | {"timestamp":"2025-11-14T10:30:45.123Z",...,"type":"INFO",...}
mqtt-publisher-1   | {"timestamp":"2025-11-14T10:30:46.000Z",...,"type":"PUBLISH",...}
mqtt-subscriber-1  | {"timestamp":"2025-11-14T10:30:46.050Z",...,"type":"RECEIVE",...}
mqtt-subscriber-2  | {"timestamp":"2025-11-14T10:30:46.051Z",...,"type":"RECEIVE",...}
...
```

**How long does it take?**
- Publishers send 100 messages each with 1-second interval
- Estimated duration: **2-3 minutes**
- Plus 30-60 seconds for cleanup and shutdown

### Step 4️⃣: Monitor Progress (Optional - Open Another Terminal)

While the test is running, open another terminal to watch:

```bash
# Watch log file growth in real-time
watch -n 1 'wc -l logs/*.jsonl'

# Or just count manually
wc -l logs/*.jsonl
```

**Expected progression:**
```
Time 0s:    0 lines  (starting up)
Time 30s:   ~100 lines (publishers sending)
Time 60s:   ~500 lines (more messages, subscribers responding)
Time 120s:  ~2000 lines (high activity)
Time 180s:  ~5000+ lines (completed)
```

### Step 5️⃣: Stop the Test

Wait for containers to finish automatically, or manually stop:

```bash
# Stop gracefully (Ctrl+C in the docker-compose terminal)
# Or in another terminal:
docker-compose down
```

**Output:**
```
mqtt-publisher-1 exited with code 0
mqtt-publisher-2 exited with code 0
mqtt-subscriber-1 exited with code 0
...
Stopping aedes-broker ...
Removing network mqtt_mqtt-network
```

### Step 6️⃣: Verify Log Files

```bash
ls -lh logs/
```

**Expected files:**
```
-rw-r--r--  broker.jsonl         (500 KB - broker events)
-rw-r--r--  pub1.jsonl           (200 KB - publisher 1 events)
-rw-r--r--  pub2.jsonl           (200 KB - publisher 2 events)
-rw-r--r--  sub1.jsonl through sub50.jsonl  (each ~100 KB)
```

**File sizes depend on:**
- Number of events logged
- Size of JSON objects
- Typical: 100-200 KB per service

### Step 7️⃣: Analyze Results

#### Quick Analysis (Generate Graphs & Stats)

```bash
python3 analyze_logs.py logs/pub1.jsonl
```

**Output includes:**
```
Loading logs from: logs/pub1.jsonl

=== Publisher Statistics ===
Total PUBLISH events: 102
Total RECEIVE events: 0
Total MEMORY events: 21
Average memory used: 45.3 MB
Peak memory: 52.1 MB

Throughput: 1.02 messages/second
...
Saved plots to: message_throughput.png, memory_usage.png
```

#### Analyze Broker Activity

```bash
python3 analyze_logs.py logs/broker.jsonl
```

Shows:
- Client connections over time
- Total messages published
- Memory usage
- Statistics graphs

#### Analyze a Subscriber

```bash
python3 analyze_logs.py logs/sub1.jsonl
```

Shows:
- Messages received by topic
- Receive rate
- Memory usage
- Connection status

### Step 8️⃣: Convert to CSV (For Excel/MATLAB)

```bash
# Convert individual files
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
python3 logs_to_csv.py logs/broker.jsonl logs/broker.csv
python3 logs_to_csv.py logs/sub1.jsonl logs/sub1.csv

# Or convert all at once
for f in logs/*.jsonl; do
  python3 logs_to_csv.py "$f" "${f%.jsonl}.csv"
done
```

**Output:** CSV files in `logs/` directory ready to open in Excel/MATLAB/Python

### Step 9️⃣: Open in Your Analysis Tool

#### Excel
1. Open Excel
2. File → Open → Select `logs/pub1.csv`
3. Create pivot tables and charts

#### MATLAB
```matlab
T = readtable('logs/pub1.csv');
disp(head(T, 10));

% Plot message frequency
figure;
histogram(T.message_number);
title('Message Distribution');
```

#### Python
```python
import pandas as pd
import matplotlib.pyplot as plt

# Load logs
df = pd.read_csv('logs/pub1.csv')

# Quick stats
print(f"Total messages: {len(df[df['type'] == 'PUBLISH'])}")
print(f"Average latency: {df['latency_ms'].mean():.2f} ms")

# Plot
df[df['type'] == 'MEMORY']['used_mb'].plot()
plt.title('Memory Usage Over Time')
plt.show()
```

---

## Alternative: Use the Helper Script

If you want everything in one command:

```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
./test-mqtt.sh 2 50 100
```

This automatically:
1. Generates config ✓
2. Cleans logs ✓
3. Runs test ✓
4. Stops containers ✓
5. Shows results ✓

---

## Expected Results Summary

| Metric | Value |
|--------|-------|
| Publishers | 2 |
| Subscribers | 50 |
| Messages per publisher | 100 |
| Total messages published | 200 |
| Total message deliveries | 10,000 (200 × 50) |
| Test duration | 2-3 minutes |
| Memory per container | 30-50 MB |
| CPU usage | <10% peak |
| Log file size | ~5-10 MB total |
| Publisher 1 log entries | ~150-200 |
| Subscriber 1 log entries | ~150-200 |
| Broker log entries | ~300-400 |

---

## Troubleshooting

### "Port 1883 already in use"
```bash
docker-compose down -v
docker rm -f $(docker ps -a -q)
```

### "logs/ Permission denied"
```bash
chmod 777 logs
```

### "No such file or directory: lib/logger.js"
```bash
# Make sure you're in the right directory
pwd  # Should show: /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

ls lib/logger.js  # Should exist
```

### "Containers exit immediately"
```bash
# Check what's wrong
docker logs mqtt-publisher-1

# Common error: connection refused
# Solution: ensure broker is healthy before publishers start
```

### "Log files are empty"
```bash
# Check if logger module is working
node -e "var Logger = require('./lib/logger.js'); console.log('OK')"

# Check container logs
docker logs aedes-broker
```

---

## Next Steps

1. ✅ Run: `python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100`
2. ✅ Start: `docker-compose up`
3. ✅ Wait: 2-3 minutes for test to complete
4. ✅ Stop: `docker-compose down`
5. ✅ Analyze: `python3 analyze_logs.py logs/pub1.jsonl`

That's it! You now have structured data ready for analysis in Python, MATLAB, Excel, or R.

---

## Questions?

See complete documentation:
- `QUICK_START_TESTING.md` - Quick reference
- `TESTING_GUIDE.md` - Detailed guide with examples
- `README_LOGGING.md` - Logging system documentation
- `SAMPLE_LOGS.md` - Example log outputs
