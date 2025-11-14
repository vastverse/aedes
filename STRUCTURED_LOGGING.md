# Structured Logging Setup - Summary

## ✅ What's Been Added

### 1. **JSON Logger Module** (`lib/logger.js`)
- Structured JSON output for all events
- Methods for logging different event types
- Timestamps (ISO 8601 + Unix milliseconds)
- Uptime tracking
- Component identification

### 2. **Updated Docker Compose Files**
- Single instance (`docker-compose.yml`)
- Multi-instance (`docker-compose.multi.yml`)
- All containers log to `logs/` directory
- JSON format for easy processing

### 3. **Python Analysis Tools**

#### `logs_to_csv.py`
Converts JSONL logs to CSV format:
```bash
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
```

#### `analyze_logs.py`
Comprehensive analysis with visualizations:
```bash
python3 analyze_logs.py logs/pub1.jsonl
```
Generates:
- Statistical summaries
- Throughput graphs
- Memory usage charts
- Component-specific insights

### 4. **Documentation**

#### `LOG_ANALYSIS.md` (NEW)
Complete guide covering:
- Log format and structure
- All log types explained
- Python/MATLAB/Excel analysis examples
- Tips and best practices

#### `DOCKER_QUICKSTART.md` (UPDATED)
Added section on:
- JSON log format
- Log types available
- Python processing examples
- CSV conversion steps

## 🚀 Quick Start

### 1. Run containers
```bash
./docker-run.sh single
```

### 2. Wait for logs to accumulate (30-60 seconds)
```bash
tail -f logs/pub1.jsonl
```

### 3. Convert to CSV
```bash
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
python3 logs_to_csv.py logs/broker.jsonl logs/broker.csv
```

### 4. Analyze with Python
```bash
python3 analyze_logs.py logs/pub1.jsonl
```

### 5. Or load in your tool:
```bash
# Python pandas
import pandas as pd
df = pd.read_csv('logs/pub1.csv')

# MATLAB
T = readtable('logs/pub1.csv');

# Excel - File → Open → logs/pub1.csv
```

## 📊 Log Files Generated

```
logs/
├── broker.jsonl     → Broker events
├── pub1.jsonl       → Publisher 1 events
├── sub1.jsonl       → Subscriber 1 events
└── (CSV versions created on demand)
```

Each file contains one JSON object per line (JSONL format):
- Easy to parse line-by-line
- Each entry is complete and independent
- No special handling needed

## 📝 Example Analysis

### Python - Message Rate
```python
import json
import pandas as pd

logs = [json.loads(line) for line in open('logs/pub1.jsonl')]
df = pd.DataFrame(logs)
df['timestamp'] = pd.to_datetime(df['timestamp'])

publishes = df[df['type'] == 'PUBLISH']
duration = (publishes['timestamp'].iloc[-1] - publishes['timestamp'].iloc[0]).total_seconds()
rate = len(publishes) / duration
print(f"Message rate: {rate:.2f} msg/sec")
```

### Python - Memory Analysis
```python
memory_logs = df[df['type'] == 'MEMORY']
memory_data = pd.json_normalize(memory_logs['data'])

print(f"Peak memory: {memory_data['used_mb'].max():.1f} MB")
print(f"Average memory: {memory_data['used_mb'].mean():.1f} MB")
```

### MATLAB - Load and Plot
```matlab
% Load CSV
T = readtable('logs/pub1.csv');

% Filter memory data
mem = T(strcmp(T.type, 'MEMORY'), :);

% Plot
plot(mem.timestamp, mem.used_mb);
title('Memory Usage Over Time');
xlabel('Time');
ylabel('Memory (MB)');
grid on;
```

## 🎯 Key Features

✅ **Structured Data** - JSON format, not plain text
✅ **Timestamps** - Both ISO 8601 and Unix milliseconds  
✅ **Component ID** - Which service generated the log
✅ **Event Types** - PUBLISH, RECEIVE, MEMORY, etc.
✅ **Detailed Metrics** - Memory, message counts, latencies
✅ **Portable** - Works with Python, MATLAB, Excel, R, etc.
✅ **Easy Conversion** - JSON → CSV in one command
✅ **Analysis Ready** - Pre-written Python analysis tools

## 📚 Files Added/Modified

### New Files:
- `lib/logger.js` - JSON logging utility
- `logs_to_csv.py` - JSONL to CSV converter
- `analyze_logs.py` - Python analysis tool
- `LOG_ANALYSIS.md` - Detailed documentation

### Modified Files:
- `docker-compose.yml` - Added JSON logging
- `docker-compose.multi.yml` - Added JSON logging
- `DOCKER_QUICKSTART.md` - Updated with logging info

## 💡 Tips

1. **Separate logs by container** when analyzing different components
2. **Use timestamps** to correlate events between containers
3. **Filter by type** to analyze specific event categories
4. **Check uptime_ms** for relative timing within a component
5. **Process in batches** for very large log files (>1GB)

## 🔗 More Information

See `LOG_ANALYSIS.md` for:
- Complete log type reference
- Advanced Python examples
- MATLAB code snippets
- Excel pivot table setup
- Troubleshooting guide

---

**Ready to analyze!** 📊
