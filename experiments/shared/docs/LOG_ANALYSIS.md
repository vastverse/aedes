# Aedes MQTT Structured Logging & Analysis Guide

## Overview

All containers now output **structured JSON logs** that can be easily processed with Python, MATLAB, Excel, or any data analysis tool. Each log entry is a complete JSON object on a single line (JSONL format).

## Log Location

Logs are stored in the `logs/` directory (created automatically when containers run):

```
logs/
├── broker.jsonl          # Broker logs
├── pub1.jsonl            # Publisher 1 logs
├── pub2.jsonl            # Publisher 2 logs (multi-instance)
├── pub3.jsonl            # Publisher 3 logs (multi-instance)
├── sub1.jsonl            # Subscriber 1 logs
├── sub2.jsonl            # Subscriber 2 logs (multi-instance)
└── sub3.jsonl            # Subscriber 3 logs (multi-instance)
```

## Log Entry Structure

Each JSON entry contains:

```json
{
  "timestamp": "2025-11-14T10:30:45.123Z",      // ISO 8601 timestamp
  "unix_timestamp": 1731500445123,              // Unix milliseconds
  "uptime_ms": 2000,                            // Milliseconds since component start
  "component": "PUB1",                          // Component that generated the log
  "type": "PUBLISH",                            // Type of event
  "data": {                                      // Event-specific data
    "message_number": 1,
    "topic": "test/channel1",
    "payload": "Spatial MQTT #1 from publisher1",
    "payload_length": 39,
    "client_id": "pub1"
  }
}
```

## Log Types

### PUBLISH
Logged when a message is published:
```json
{
  "type": "PUBLISH",
  "data": {
    "message_number": 45,
    "topic": "test/channel1",
    "payload": "Message content here",
    "payload_length": 20,
    "client_id": "publisher-123"
  }
}
```

### RECEIVE
Logged when a message is received by a subscriber:
```json
{
  "type": "RECEIVE",
  "data": {
    "message_number": 45,
    "topic": "test/channel1",
    "message": "Message content here",
    "message_length": 20
  }
}
```

### MEMORY
Logged periodically to track memory usage:
```json
{
  "type": "MEMORY",
  "data": {
    "free_mb": 156,
    "total_mb": 512,
    "used_mb": 356,
    "usage_percent": 69.5
  }
}
```

### CONNECTION
Logged when clients connect/disconnect:
```json
{
  "type": "CONNECTION",
  "data": {
    "client_id": "client-abc123",
    "action": "CONNECT",
    "total_connected": 3
  }
}
```

### SUBSCRIPTION
Logged when clients subscribe/unsubscribe:
```json
{
  "type": "SUBSCRIPTION",
  "data": {
    "client_id": "client-abc123",
    "topics": ["test/+", "spatial/#"],
    "action": "SUBSCRIBE"
  }
}
```

### STATS
Logged periodically (every 10-15 seconds) for aggregate statistics:
```json
{
  "type": "STATS",
  "data": {
    "connected_clients": 3,
    "total_published": 450,
    "uptime_seconds": 45,
    "total_received": 450,
    "free_memory_mb": 156,
    "total_memory_mb": 512
  }
}
```

### ERROR
Logged when errors occur:
```json
{
  "type": "ERROR",
  "data": {
    "message": "Connection error",
    "error": "ECONNREFUSED: Connection refused",
    "stack": "Error stack trace..."
  }
}
```

### INFO
Informational messages:
```json
{
  "type": "INFO",
  "data": {
    "message": "Connected to broker",
    "details": {
      "host": "broker",
      "port": 1883
    }
  }
}
```

## Converting to CSV

Use the provided `logs_to_csv.py` script to convert JSON logs to CSV:

```bash
# Convert single file
python3 logs_to_csv.py logs/broker.jsonl logs/broker.csv

# Convert all publisher logs
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
python3 logs_to_csv.py logs/pub2.jsonl logs/pub2.csv

# Convert all subscriber logs
python3 logs_to_csv.py logs/sub1.jsonl logs/sub1.csv
python3 logs_to_csv.py logs/sub2.jsonl logs/sub2.csv
```

The resulting CSV files will have:
- Separate columns for each field
- Flattened nested data
- Compatible with Excel, MATLAB, R, etc.

**Example CSV output:**
```csv
timestamp,unix_timestamp,uptime_ms,component,type,message_number,topic,payload,payload_length,client_id,free_mb,total_mb,used_mb,usage_percent
2025-11-14T10:30:45.123Z,1731500445123,2000,PUB1,PUBLISH,1,test/channel1,Spatial MQTT #1...,39,pub1,,,,,
2025-11-14T10:30:45.456Z,1731500445456,2200,SUB1,RECEIVE,1,test/channel1,Spatial MQTT #1...,39,,,,,,
2025-11-14T10:30:45.789Z,1731500445789,2500,PUB1,MEMORY,,,,,,,156,512,356,69
```

## Python Analysis

### Quick Analysis with the Provided Script

```bash
python3 analyze_logs.py logs/pub1.jsonl
```

This generates:
- Statistical summaries
- Visualization plots (throughput, memory)
- Export files

### Custom Python Analysis

```python
import json
import pandas as pd

# Load JSON logs
def load_logs(filename):
    logs = []
    with open(filename) as f:
        for line in f:
            if line.strip():
                logs.append(json.loads(line))
    return pd.DataFrame(logs)

# Load data
df = pd.DataFrame(logs)
df['timestamp'] = pd.to_datetime(df['timestamp'])

# Filter by type
publishes = df[df['type'] == 'PUBLISH']
memory = df[df['type'] == 'MEMORY']

# Basic statistics
print(f"Total messages: {len(publishes)}")
print(f"Time span: {df['timestamp'].max() - df['timestamp'].min()}")
print(f"Components: {df['component'].unique()}")

# Message rate
if len(publishes) > 1:
    duration = (publishes['timestamp'].iloc[-1] - publishes['timestamp'].iloc[0]).total_seconds()
    rate = len(publishes) / duration if duration > 0 else 0
    print(f"Message rate: {rate:.2f} msg/sec")

# Memory analysis
if not memory.empty:
    # Flatten nested data
    mem_data = pd.json_normalize(memory['data'])
    print(f"Peak memory: {mem_data['used_mb'].max():.1f} MB")
    print(f"Avg memory: {mem_data['used_mb'].mean():.1f} MB")
```

### Advanced Analysis Example

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load and prepare data
logs = []
with open('logs/pub1.jsonl') as f:
    for line in f:
        logs.append(json.loads(line))

df = pd.DataFrame(logs)
df['timestamp'] = pd.to_datetime(df['timestamp'])

# Split by type
pub_df = df[df['type'] == 'PUBLISH'].copy()
mem_df = df[df['type'] == 'MEMORY'].copy()

# Unflatten memory data
mem_data = pd.json_normalize(mem_df['data'])
mem_data['timestamp'] = mem_df['timestamp'].values

# Create visualizations
fig, axes = plt.subplots(2, 1, figsize=(12, 8))

# Plot 1: Cumulative messages
axes[0].plot(pub_df['timestamp'], range(len(pub_df)))
axes[0].set_title('Cumulative Messages Published')
axes[0].set_ylabel('Count')
axes[0].grid(True)

# Plot 2: Memory usage
axes[1].plot(mem_data['timestamp'], mem_data['used_mb'], label='Used')
axes[1].plot(mem_data['timestamp'], mem_data['free_mb'], label='Free')
axes[1].set_title('Memory Usage Over Time')
axes[1].set_ylabel('Memory (MB)')
axes[1].set_xlabel('Time')
axes[1].legend()
axes[1].grid(True)

plt.tight_layout()
plt.savefig('analysis.png', dpi=100)
plt.show()
```

## MATLAB Analysis

### Load JSON Data in MATLAB

```matlab
% Read JSONL file
fid = fopen('logs/pub1.jsonl');
logs = [];
while ~feof(fid)
    line = fgetl(fid);
    if ischar(line) && ~isempty(line)
        log = jsondecode(line);
        logs = [logs; log];
    end
end
fclose(fid);

% Convert to table
T = struct2table(logs);
```

### Load CSV Data in MATLAB

```matlab
% Simple CSV import
T = readtable('logs/pub1.csv');

% Display basic stats
disp(T(1:5, :));  % Show first 5 rows
disp(summary(T));  % Summary statistics
```

### Basic Analysis in MATLAB

```matlab
% Filter by type
pub_logs = T(strcmp(T.type, 'PUBLISH'), :);
mem_logs = T(strcmp(T.type, 'MEMORY'), :);

% Statistics
fprintf('Total messages: %d\n', height(pub_logs));
fprintf('Peak memory: %.1f MB\n', max(mem_logs.used_mb));
fprintf('Avg memory: %.1f MB\n', mean(mem_logs.used_mb));

% Plotting
figure(1);
plot(mem_logs.timestamp, mem_logs.used_mb);
xlabel('Time');
ylabel('Memory (MB)');
title('Memory Usage');
grid on;
```

## Excel/Spreadsheet Analysis

1. **Convert to CSV:**
   ```bash
   python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
   ```

2. **Open in Excel:**
   - File → Open → Select CSV file
   - Choose delimited format

3. **Create pivot tables and charts:**
   - Select data range
   - Insert → Pivot Table
   - Add filters, calculations, visualizations

## Tips & Best Practices

1. **Separate logs by component** when analyzing:
   ```python
   broker_logs = df[df['component'] == 'BROKER']
   pub_logs = df[df['component'] == 'PUB1']
   sub_logs = df[df['component'] == 'SUB1']
   ```

2. **Use timestamps for correlation** between components:
   ```python
   # Find which subscriber received each published message
   pub_times = pub_df['timestamp'].values
   sub_times = sub_df['timestamp'].values
   ```

3. **Extract nested data:**
   ```python
   # Flatten nested 'data' column
   data_df = pd.json_normalize(df['data'])
   ```

4. **Filter by time window:**
   ```python
   start = pd.to_datetime('2025-11-14 10:30:00')
   end = pd.to_datetime('2025-11-14 10:35:00')
   filtered = df[(df['timestamp'] >= start) & (df['timestamp'] <= end)]
   ```

5. **Calculate message latency:**
   ```python
   # Assuming topics match between pub and sub
   latencies = []
   for _, pub_row in pub_df.iterrows():
       matching_sub = sub_df[
           (sub_df['topic'] == pub_row['topic']) &
           (sub_df['timestamp'] > pub_row['timestamp'])
       ].iloc[0]
       latency = (matching_sub['timestamp'] - pub_row['timestamp']).total_seconds()
       latencies.append(latency)
   ```

## Troubleshooting

**Logs not appearing?**
- Check `logs/` directory exists: `ls -la logs/`
- Verify containers are running: `docker ps`
- Check container logs: `docker logs aedes-broker`

**CSV conversion errors?**
- Ensure input file is valid JSONL (one JSON per line)
- Check Python has pandas installed: `pip3 install pandas`

**MATLAB can't read CSV?**
- Make sure CSV is properly formatted
- Try importing manually: Data tab → From File

## References

- JSONL Format: http://jsonlines.org/
- Pandas Documentation: https://pandas.pydata.org/
- MATLAB Tables: https://mathworks.com/help/matlab/tables.html
