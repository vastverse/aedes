# Remote Testing Logging Guide

## Overview

The remote testing setup uses **separate log directories** to distinguish between local broker tests and remote broker tests, plus broker-side logging for comprehensive analysis.

## Log Directory Structure

```
aedes/
├── logs/                          # Local broker tests (docker-compose.yml)
│   ├── pub1.jsonl
│   ├── pub2.jsonl
│   └── sub*.jsonl
│
└── remote-testing/
    ├── remote-logs/               # Remote test CLIENT logs
    │   ├── pub1.jsonl            # Publishers connecting to Azure broker
    │   ├── pub2.jsonl
    │   ├── sub1.jsonl            # Subscribers connecting to Azure broker
    │   └── sub2.jsonl
    │
    └── broker-logs/               # Remote test BROKER logs
        └── broker.jsonl           # All broker events (Azure VM)
```

## Log Separation Benefits

| Directory | Purpose | Source | Contains |
|-----------|---------|--------|----------|
| `logs/` | Local testing | docker-compose.yml | Client logs when testing local broker |
| `remote-logs/` | Remote testing | docker-compose.clients-*.yml | Client logs when testing Azure broker |
| `broker-logs/` | Broker events | Azure VM broker | All MQTT events at broker level |

## Broker Logging (New Feature!)

The broker now logs **all MQTT events** for post-processing and analysis:

### Events Logged

1. **CLIENT_CONNECT** - Client connection events
2. **CLIENT_DISCONNECT** - Client disconnection events  
3. **PUBLISH** - All messages published through broker
4. **SUBSCRIBE** - All subscription requests
5. **STATS** - Periodic statistics (every 10 seconds)

### Log Format

All logs are in **JSON Lines format** (.jsonl) for easy parsing:

```json
{"timestamp":"2024-12-02T10:30:45.123Z","component":"BROKER","event":"CLIENT_CONNECT","client_id":"remote-publisher1","clients":3}
{"timestamp":"2024-12-02T10:30:46.456Z","component":"BROKER","event":"PUBLISH","msg_num":1,"topic":"test/pub1/data","payload":"{...}","client_id":"remote-publisher1"}
{"timestamp":"2024-12-02T10:30:55.789Z","component":"BROKER","event":"STATS","connected_clients":5,"total_published":100,"memory_used_mb":42,"memory_total_mb":4096,"uptime_seconds":15}
```

## Usage Examples

### 1. Clean Remote Logs Before Testing

```bash
cd remote-testing

# Clean client logs
rm -rf remote-logs && mkdir -p remote-logs

# Clean broker logs (if testing locally with broker-logs mount)
rm -rf broker-logs && mkdir -p broker-logs
```

### 2. Run Remote Tests

```bash
cd remote-testing/clients
export MQTT_BROKER_HOST=4.221.224.138

# Run test
docker compose -f docker-compose.clients-normal.yml up

# Logs go to: remote-testing/remote-logs/
```

### 3. Retrieve Broker Logs from Azure

```bash
# Option A: SCP from Azure VM
scp -i ~/.ssh/id_rsa azureuser@4.221.224.138:~/logs/*.jsonl remote-testing/broker-logs/

# Option B: If you mounted volume correctly on Azure
# Logs are already in broker-logs/ via volume mount
```

### 4. Analyze All Logs

```bash
cd remote-testing

# Analyze client-side logs
python3 ../analyze_logs.py remote-logs/pub1.jsonl
python3 ../analyze_logs.py remote-logs/sub1.jsonl

# Analyze broker-side logs
python3 ../analyze_logs.py broker-logs/broker.jsonl

# Convert to CSV for Excel/Pandas
python3 ../logs_to_csv.py remote-logs/pub1.jsonl remote-logs/pub1.csv
python3 ../logs_to_csv.py broker-logs/broker.jsonl broker-logs/broker.csv
```

## Broker Log Analysis Use Cases

### 1. Verify Message Delivery

Correlate client PUBLISH events with broker PUBLISH events:

```bash
# Count client publishes
grep '"event":"PUBLISH"' remote-logs/pub1.jsonl | wc -l

# Count broker received publishes
grep '"event":"PUBLISH"' broker-logs/broker.jsonl | wc -l

# Should match if all messages delivered
```

### 2. Track Connection Lifecycle

```bash
# See all connections
grep '"event":"CLIENT_CONNECT"' broker-logs/broker.jsonl

# See all disconnections
grep '"event":"CLIENT_DISCONNECT"' broker-logs/broker.jsonl
```

### 3. Monitor Broker Performance

```bash
# View periodic stats
grep '"event":"STATS"' broker-logs/broker.jsonl | tail -20

# Calculate average clients over time
grep '"event":"STATS"' broker-logs/broker.jsonl | jq -r '.connected_clients' | awk '{sum+=$1; count++} END {print sum/count}'

# Calculate message throughput (messages/second)
grep '"event":"STATS"' broker-logs/broker.jsonl | jq -r '.total_published' | tail -2
```

### 4. Debug Subscription Issues

```bash
# See what topics clients subscribed to
grep '"event":"SUBSCRIBE"' broker-logs/broker.jsonl | jq '.topics'

# Check if specific client subscribed
grep '"event":"SUBSCRIBE"' broker-logs/broker.jsonl | grep "remote-subscriber1"
```

## Log Rotation & Cleanup

### Manual Cleanup

```bash
# Clean remote test logs
rm -rf remote-testing/remote-logs/*.jsonl

# Clean broker logs
rm -rf remote-testing/broker-logs/*.jsonl

# Clean local test logs
rm -rf logs/*.jsonl
```

### Archive Old Logs

```bash
# Create timestamped archive
timestamp=$(date +%Y%m%d_%H%M%S)
tar -czf logs_archive_${timestamp}.tar.gz remote-testing/remote-logs remote-testing/broker-logs

# Move to archive directory
mkdir -p archives
mv logs_archive_${timestamp}.tar.gz archives/
```

## Best Practices

1. **Clean logs between test runs** - Prevents mixing data from different tests
2. **Analyze broker logs after tests** - Provides broker-side view of message flow
3. **Keep broker-logs separate** - Don't mix with client logs for clarity
4. **Archive important test results** - Save logs from benchmark runs
5. **Use timestamps** - Correlate events across client and broker logs

## Gitignore

Both `remote-logs/` and `broker-logs/` are automatically ignored by git:

```
remote-testing/remote-logs/
remote-testing/broker-logs/
```

This prevents accidentally committing test data to the repository.

---

## Quick Command Reference

```bash
# Clean before test
rm -rf remote-testing/remote-logs && mkdir -p remote-testing/remote-logs

# Run remote test
cd remote-testing/clients && docker compose -f docker-compose.clients-normal.yml up

# Get broker logs from Azure
scp -i ~/.ssh/id_rsa azureuser@<IP>:~/logs/*.jsonl remote-testing/broker-logs/

# Analyze everything
cd remote-testing
python3 ../analyze_logs.py remote-logs/*.jsonl
python3 ../analyze_logs.py broker-logs/broker.jsonl

# Archive results
tar -czf test_results_$(date +%Y%m%d).tar.gz remote-logs/ broker-logs/
```
