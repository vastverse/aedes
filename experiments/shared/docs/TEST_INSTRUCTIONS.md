# Running MQTT Broker Tests

## Quick Start

### Terminal 1 - Normal MQTT Test
```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
./run-normal-test.sh
```

### Terminal 2 - Spatial MQTT Test
```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
./run-spatial-test.sh
```

---

## What Each Test Does

### Normal MQTT Test (`run-normal-test.sh`)
- Connects to VM1: **4.221.224.138:1883**
- 1 publisher sends 100 messages (1/second) to topic `test/topic`
- 10 subscribers receive all messages
- Expected: All 10 subscribers get all 100 messages (1000 total deliveries)
- Publisher auto-exits after sending 100 messages (~110 seconds)

### Spatial MQTT Test (`run-spatial-test.sh`)
- Connects to VM2: **102.37.63.42:1883** (MQTT) + **37777** (VAST overlay)
- 1 publisher at position (50,50) with radius 10
- 10 subscribers at various positions with radius 50
- Expected: Subscribers within range receive messages (spatial filtering)
- Publisher auto-exits after sending 100 messages (~110 seconds)

---

## Monitoring Progress

### Watch Publisher Complete
The publisher will print JSON logs:
```json
{"timestamp":"...","type":"PUBLISH","message_number":1,"topic":"..."}
{"timestamp":"...","type":"PUBLISH","message_number":2,"topic":"..."}
...
{"timestamp":"...","type":"COMPLETE","total_published":100}
```

### Watch Subscriber Receive
Each subscriber will print:
```json
{"timestamp":"...","type":"RECEIVE","message_count":1,"topic":"..."}
{"timestamp":"...","type":"RECEIVE","message_count":2,"topic":"..."}
```

---

## Manual Commands (Alternative)

### Normal MQTT Test - Step by Step
```bash
# Terminal 1
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
export MQTT_BROKER_HOST=4.221.224.138

# Build (first time)
docker compose -f docker-compose.test-normal.yml build

# Run test
docker compose -f docker-compose.test-normal.yml up

# Stop when done (Ctrl+C or separate terminal)
docker compose -f docker-compose.test-normal.yml down
```

### Spatial MQTT Test - Step by Step
```bash
# Terminal 2
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
export MQTT_BROKER_HOST=102.37.63.42

# Build (first time)
docker compose -f docker-compose.test-spatial.yml build

# Run test
docker compose -f docker-compose.test-spatial.yml up

# Stop when done (Ctrl+C or separate terminal)
docker compose -f docker-compose.test-spatial.yml down
```

---

## After Tests Complete

### Download Broker Logs for Analysis

**Normal Broker Logs:**
```bash
ssh -i ~/.ssh/id_rsa azureuser@4.221.224.138 "docker logs aedes-broker-normal --since 5m" > logs/normal-test-$(date +%Y%m%d-%H%M%S).jsonl
```

**Spatial Broker Logs:**
```bash
ssh -i ~/.ssh/id_rsa azureuser@102.37.63.42 "docker logs aedes-broker-spatial --since 5m" > logs/spatial-test-$(date +%Y%m%d-%H%M%S).jsonl
```

### Analyze Performance
```bash
python3 analyze_logs.py logs/normal-test-YYYYMMDD-HHMMSS.jsonl
python3 analyze_logs.py logs/spatial-test-YYYYMMDD-HHMMSS.jsonl
```

---

## Troubleshooting

### Clients not connecting?
1. Check broker is running: `ssh azureuser@4.221.224.138 "docker ps | grep aedes"`
2. Check network connectivity: `ping 4.221.224.138`
3. Check logs in real-time: `docker compose logs -f test-publisher`

### Want to rebuild images?
```bash
docker compose -f docker-compose.test-normal.yml build --no-cache
docker compose -f docker-compose.test-spatial.yml build --no-cache
```

### Clean up old containers?
```bash
docker compose -f docker-compose.test-normal.yml down
docker compose -f docker-compose.test-spatial.yml down
```
