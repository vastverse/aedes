# Complete Structured Logging Setup Guide

## 🎯 Overview

You now have a **complete structured logging system** for the Aedes MQTT broker. All events are logged in JSON format and can be easily processed with Python, MATLAB, Excel, or any data analysis tool.

## 📦 What's Included

### Core Components

| File | Purpose |
|------|---------|
| `lib/logger.js` | JSON logging utility for Node.js |
| `docker-compose.yml` | Single instance with JSON logging |
| `docker-compose.multi.yml` | Multi-instance with JSON logging |
| `logs/` | Directory where all logs are stored |

### Python Tools

| File | Purpose |
|------|---------|
| `logs_to_csv.py` | Convert JSONL to CSV format |
| `analyze_logs.py` | Full analysis with statistics & plots |

### Documentation

| File | Purpose |
|------|---------|
| `DOCKER_QUICKSTART.md` | Quick start guide (updated) |
| `DOCKER_SETUP.md` | Detailed Docker setup |
| `LOG_ANALYSIS.md` | Complete log analysis reference |
| `STRUCTURED_LOGGING.md` | Summary of structured logging |
| `SAMPLE_LOGS.md` | Example log outputs |

## 🚀 Quick Start (5 minutes)

### Step 1: Start the containers
```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
./docker-run.sh single
```

### Step 2: Wait for logs (30-60 seconds)
```bash
# In another terminal, monitor logs
tail -f logs/pub1.jsonl
```

### Step 3: Stop and analyze
```bash
# Stop containers
./docker-run.sh stop

# Convert to CSV
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
python3 logs_to_csv.py logs/broker.jsonl logs/broker.csv

# Analyze
python3 analyze_logs.py logs/pub1.jsonl
```

### Step 4: Open results
- CSV files: Open in Excel/MATLAB/Python
- Analysis: Check generated PNG plots
- Sample output: See `SAMPLE_LOGS.md`

## 📊 Log Structure

Each log entry is a complete JSON object:

```json
{
  "timestamp": "2025-11-14T10:30:45.123Z",
  "unix_timestamp": 1731500445123,
  "uptime_ms": 2000,
  "component": "PUB1",
  "type": "PUBLISH",
  "data": {
    "message_number": 1,
    "topic": "test/channel1",
    "payload": "Message content...",
    "payload_length": 39,
    "client_id": "pub1"
  }
}
```

### Fields Explained

- **timestamp**: ISO 8601 format, perfect for datetime operations
- **unix_timestamp**: Milliseconds since epoch, use for precise timing
- **uptime_ms**: How long the component has been running
- **component**: Which service generated this log (BROKER, PUB1, SUB1, etc.)
- **type**: Event type (PUBLISH, RECEIVE, MEMORY, CONNECTION, etc.)
- **data**: Event-specific information, structure varies by type

## 📁 Log Files Generated

When you run containers, these files are created in `logs/`:

```
logs/
├── broker.jsonl      # Broker events (connections, publishes, subscriptions)
├── pub1.jsonl        # Publisher 1 (messages sent, memory usage)
├── pub2.jsonl        # Publisher 2 (if multi-instance)
├── pub3.jsonl        # Publisher 3 (if multi-instance)
├── sub1.jsonl        # Subscriber 1 (messages received, memory usage)
├── sub2.jsonl        # Subscriber 2 (if multi-instance)
└── sub3.jsonl        # Subscriber 3 (if multi-instance)
```

Each file contains one JSON object per line (JSONL format).

## 🔍 Available Log Types

| Type | Source | Contains |
|------|--------|----------|
| **PUBLISH** | Broker | Message published with topic & payload |
| **RECEIVE** | Subscriber | Message received with topic & content |
| **MEMORY** | Publisher/Subscriber | Free/total/used memory stats |
| **CONNECTION** | Broker | Client connect/disconnect events |
| **SUBSCRIPTION** | Broker | Topic subscriptions/unsubscriptions |
| **STATS** | All | Periodic aggregate statistics |
| **ERROR** | Any | Error events with stack traces |
| **INFO** | Any | Informational messages |

## 🐍 Python Analysis

### Quick Analysis
```bash
python3 analyze_logs.py logs/pub1.jsonl
```
Generates:
- Statistical summaries
- Graphs (throughput, memory)
- CSV export (if desired)

### Manual Analysis
```python
import json
import pandas as pd

# Load JSON logs
logs = [json.loads(line) for line in open('logs/pub1.jsonl')]
df = pd.DataFrame(logs)

# Convert timestamp to datetime
df['timestamp'] = pd.to_datetime(df['timestamp'])

# Filter by type
publishes = df[df['type'] == 'PUBLISH']
memory = df[df['type'] == 'MEMORY']

# Calculate metrics
msg_count = len(publishes)
duration = (df['timestamp'].max() - df['timestamp'].min()).total_seconds()
msg_rate = msg_count / duration if duration > 0 else 0

print(f"Messages: {msg_count}")
print(f"Duration: {duration:.1f}s")
print(f"Rate: {msg_rate:.2f} msg/sec")

# Memory analysis
if not memory.empty:
    mem_data = pd.json_normalize(memory['data'])
    print(f"Peak memory: {mem_data['used_mb'].max():.1f} MB")
    print(f"Avg memory: {mem_data['used_mb'].mean():.1f} MB")
```

### Visualization
```python
import matplotlib.pyplot as plt

# Plot cumulative messages
fig, ax = plt.subplots()
pub_data = df[df['type'] == 'PUBLISH'].sort_values('timestamp')
ax.plot(pub_data['timestamp'], range(len(pub_data)))
ax.set_title('Messages Published Over Time')
ax.set_xlabel('Time')
ax.set_ylabel('Cumulative Count')
plt.savefig('message_rate.png')
```

## 📊 MATLAB Analysis

### Load CSV Data
```matlab
% Load CSV file
T = readtable('logs/pub1.csv');

% Show first few rows
disp(head(T));

% Summary statistics
summary(T);
```

### Filter and Analyze
```matlab
% Filter by type
pub = T(strcmp(T.type, 'PUBLISH'), :);
mem = T(strcmp(T.type, 'MEMORY'), :);

% Calculate message rate
duration = seconds(pub.timestamp(end) - pub.timestamp(1));
rate = height(pub) / duration;
fprintf('Message rate: %.2f msg/sec\n', rate);

% Memory analysis
mem_data = readtable('logs/pub1.csv');
mem_rows = strcmp(mem_data.type, 'MEMORY');
memory_used = mem_data.used_mb(mem_rows);
fprintf('Peak memory: %.1f MB\n', max(memory_used));
fprintf('Avg memory: %.1f MB\n', mean(memory_used));
```

### Plotting
```matlab
% Plot message count over time
figure(1);
plot(pub.timestamp, 1:height(pub), 'b-', 'LineWidth', 2);
xlabel('Time');
ylabel('Cumulative Messages');
title('Publisher Throughput');
grid on;

% Plot memory usage
figure(2);
plot(mem.timestamp, mem.used_mb, 'r-', 'LineWidth', 2);
hold on;
plot(mem.timestamp, mem.free_mb, 'g-', 'LineWidth', 2);
xlabel('Time');
ylabel('Memory (MB)');
legend('Used', 'Free');
title('Memory Usage Over Time');
grid on;
```

## 📈 Excel/Spreadsheet Analysis

### Step 1: Convert to CSV
```bash
python3 logs_to_csv.py logs/broker.jsonl logs/broker.csv
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
python3 logs_to_csv.py logs/sub1.jsonl logs/sub1.csv
```

### Step 2: Open in Excel
1. Open Excel
2. File → Open
3. Select CSV file
4. Choose "Delimited" with comma separator

### Step 3: Create Analysis
- Sort by timestamp column
- Use filters to select specific log types
- Create pivot tables for aggregation
- Add formulas for calculations
- Create charts for visualization

### Step 4: Sample Formulas
```excel
=COUNTIF(A:A,"PUBLISH")           # Count publish events
=MAX(K:K)                          # Peak memory usage
=AVERAGE(K:K)                      # Average memory usage
=XLOOKUP("STATS",D:D,E:E)         # Find stats entries
```

## 🔗 Correlating Logs Across Components

When analyzing multiple components, use timestamps to correlate events:

```python
# Load logs from all components
broker = pd.read_csv('logs/broker.csv')
pub1 = pd.read_csv('logs/pub1.csv')
sub1 = pd.read_csv('logs/sub1.csv')

# Convert timestamps
for df in [broker, pub1, sub1]:
    df['timestamp'] = pd.to_datetime(df['timestamp'])

# Find when messages flow through the system
publishes = pub1[pub1['type'] == 'PUBLISH'].copy()
receives = sub1[sub1['type'] == 'RECEIVE'].copy()

# Calculate latency for each message
latencies = []
for _, pub_msg in publishes.iterrows():
    matching_recv = receives[
        (receives['timestamp'] > pub_msg['timestamp']) &
        (receives['topic'] == pub_msg['topic'])
    ].iloc[0] if any(receives['timestamp'] > pub_msg['timestamp']) else None
    
    if matching_recv is not None:
        latency_ms = (matching_recv['timestamp'] - pub_msg['timestamp']).total_seconds() * 1000
        latencies.append(latency_ms)

print(f"Avg latency: {sum(latencies)/len(latencies):.2f}ms")
print(f"Max latency: {max(latencies):.2f}ms")
print(f"Min latency: {min(latencies):.2f}ms")
```

## 💾 Handling Large Log Files

For very large log files (>1GB), process in chunks:

```python
import pandas as pd

# Read in chunks
chunk_size = 100000
chunks = []

for chunk in pd.read_csv('logs/broker.csv', chunksize=chunk_size):
    # Process chunk
    publishes = chunk[chunk['type'] == 'PUBLISH']
    chunks.append(publishes)

# Combine results
result = pd.concat(chunks)
```

## 🛠️ Troubleshooting

**Logs directory not created?**
```bash
mkdir -p logs
# Then run containers again
./docker-run.sh single
```

**No logs appearing?**
```bash
# Check if logs directory is accessible
ls -la logs/

# Check container logs directly
docker logs aedes-broker
docker logs mqtt-publisher-1
docker logs mqtt-subscriber-1
```

**Python import errors?**
```bash
pip3 install pandas matplotlib numpy
# Or with conda:
conda install pandas matplotlib numpy
```

**CSV conversion fails?**
```bash
# Ensure input is valid JSONL (one JSON per line)
head logs/pub1.jsonl
# Each line should be valid JSON

# Check for encoding issues
file logs/pub1.jsonl
```

## 📚 Additional Resources

- **JSONL Format**: http://jsonlines.org/
- **Pandas Docs**: https://pandas.pydata.org/docs/
- **MATLAB Tables**: https://mathworks.com/help/matlab/tables.html
- **Python datetime**: https://docs.python.org/3/library/datetime.html

## 📝 Next Steps

1. **Run containers** with `./docker-run.sh single`
2. **Let them run** for 30-60 seconds
3. **Analyze logs** with `python3 analyze_logs.py logs/pub1.jsonl`
4. **Convert to CSV** with `python3 logs_to_csv.py`
5. **Open in your tool** (Python, MATLAB, Excel, etc.)
6. **Create custom analysis** based on your needs

---

**Ready to start?** Run:
```bash
./docker-run.sh single
```

Then in another terminal:
```bash
python3 analyze_logs.py logs/pub1.jsonl
```

Enjoy analyzing your MQTT data! 📊
