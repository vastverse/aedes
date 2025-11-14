# 🗺️ Spatial MQTT Testing Guide

## Overview

This guide explains how to run and compare **Spatial MQTT** (location-aware pub/sub) vs **Normal MQTT** (standard topic-based pub/sub) using Docker Compose configurations.

---

## Quick Comparison

| Aspect | Normal MQTT | Spatial MQTT |
|--------|------------|-------------|
| **Topic Format** | `test/pub1/data` | `sp: <{"x":20,"y":20,"radius":5,"channel":1}>` |
| **Subscription** | Topic wildcards (`test/+/data`) | Spatial zones with coordinates |
| **Use Case** | Generic pub/sub | Location-based IoT, gaming, drones |
| **Docker Compose** | `docker-compose.yml` | `docker-compose.spatial.yml` |
| **Port** | 1883 | 1884 |
| **Container Prefix** | `mqtt-publisher-X` | `mqtt-spatial-publisher-X` |

---

## Running Normal MQTT

### Start the normal MQTT test:

```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

# Clean logs
rm -rf logs && mkdir -p logs

# Run normal MQTT setup (2 publishers, 5 subscribers, 100 messages each)
docker-compose up
```

**What happens:**
- 1 broker listening on port 1883
- 2 publishers sending to `test/pub1/data` and `test/pub2/data`
- 5 subscribers receiving from `test/+/data` (all messages)
- All subscribers receive all messages from both publishers

**Stop with:** `Ctrl+C` then `docker-compose down`

---

## Running Spatial MQTT

### Start the spatial MQTT test:

```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

# Clean logs (use different folder to avoid conflicts)
rm -rf logs_spatial && mkdir -p logs_spatial

# Run spatial MQTT setup
docker-compose -f docker-compose.spatial.yml up
```

**What happens:**
- 1 broker listening on port 1884 (separate from normal MQTT)
- 2 publishers at different locations:
  - Publisher 1: Location (20, 20) with radius 5
  - Publisher 2: Location (80, 80) with radius 5
- 5 subscribers in zone (30, 30) with radius 40
  - **All 5 will receive messages from Publisher 1** (within spatial range)
  - **None will receive from Publisher 2** (outside spatial range)

**Stop with:** `Ctrl+C` then `docker-compose -f docker-compose.spatial.yml down`

---

## Spatial Configuration Details

### Publishers

**Publisher 1:**
```javascript
{
  clientId: 'spatial-publisher1',
  location: { x: 20, y: 20, radius: 5, channel: 1 },
  topic: 'sp: <{"x":20,"y":20,"radius":5,"channel":1}>',
  messages: 100,
  interval: 1000ms
}
```

**Publisher 2:**
```javascript
{
  clientId: 'spatial-publisher2',
  location: { x: 80, y: 80, radius: 5, channel: 1 },
  topic: 'sp: <{"x":80,"y":80,"radius":5,"channel":1}>',
  messages: 100,
  interval: 1000ms
}
```

### Subscribers

**All 5 Subscribers:**
```javascript
{
  clientIds: 'spatial-subscriber-1' through 'spatial-subscriber-5',
  subscriptionZone: { x: 30, y: 30, radius: 40, channel: 1 },
  topic: 'sp: <{"x":30,"y":30,"radius":40,"channel":1}>'
}
```

**Spatial Coverage:**
```
        Subscriber Zone (30,30,r=40)
              |
            --+--
            /     \
         (  o       )
         | X  Z_pub1|  X = Publisher 1 (20,20,r=5) - INSIDE ZONE
         |           |  Z = Subscriber Zone
         |   Pub2    |  Pub2 = Publisher 2 (80,80,r=5) - OUTSIDE ZONE
         (  o X   o  )
            \___/
```

---

## Comparing Results

### Run both setups side by side:

**Terminal 1 - Normal MQTT:**
```bash
docker-compose up
```

**Terminal 2 - Spatial MQTT:**
```bash
docker-compose -f docker-compose.spatial.yml up
```

### Monitoring in Real-time:

**Terminal 3 - Watch normal MQTT logs:**
```bash
tail -f logs/broker.jsonl | grep "PUBLISH"
```

**Terminal 4 - Watch spatial MQTT logs:**
```bash
tail -f logs_spatial/broker.jsonl | grep "PUBLISH"
```

---

## Key Differences to Observe

### 1. Message Delivery
- **Normal MQTT**: All subscribers receive all messages (broadcast)
- **Spatial MQTT**: Only subscribers in spatial zone receive messages (filtered)

### 2. Topic Complexity
- **Normal MQTT**: Simple topic strings with wildcards
- **Spatial MQTT**: JSON-encoded spatial coordinates in topic name

### 3. Performance Metrics to Compare

When analyzing logs, look for:

```bash
# Message count
grep -c "PUBLISH" logs/pub1.jsonl
grep -c "PUBLISH" logs_spatial/pub1.jsonl

# Total delivered messages
echo "Normal MQTT:"
grep -c "RECEIVE" logs/sub1.jsonl  # Should be 200 (100 from each publisher)
echo "Spatial MQTT:"
grep -c "RECEIVE" logs_spatial/sub1.jsonl  # Should be 100 (only from pub1)

# Latency comparison
python3 analyze_logs.py logs/pub1.jsonl
python3 analyze_logs.py logs_spatial/pub1.jsonl
```

---

## Expected Results

### Normal MQTT Setup
- **Total published messages**: 200 (100 × 2 publishers)
- **Messages received per subscriber**: 200 (all subscribers get all messages)
- **Total message deliveries**: 200 × 5 = 1,000

### Spatial MQTT Setup
- **Total published messages**: 200 (100 × 2 publishers)
- **Messages from Pub1 (in zone)**: 100 per subscriber × 5 = 500 deliveries
- **Messages from Pub2 (out of zone)**: 0 (filtered out)
- **Total message deliveries**: 500 (50% less than normal MQTT)

---

## Advanced Configuration

To create a custom spatial setup, edit `docker-compose.spatial.yml`:

### Example: Overlapping Zones

```yaml
publisher1:
  location: { x: 0, y: 0, radius: 20 }
  
publisher2:
  location: { x: 40, y: 0, radius: 20 }

subscriber1:  # Zone around pub1
  zone: { x: 10, y: 0, radius: 25 }

subscriber2:  # Zone around pub2
  zone: { x: 50, y: 0, radius: 25 }

subscriber3:  # Overlapping both
  zone: { x: 20, y: 0, radius: 30 }
```

---

## Analysis Tools

### Analyze spatial MQTT logs:

```bash
# Analyze spatial publisher 1
python3 analyze_logs.py logs_spatial/pub1.jsonl

# Analyze spatial subscriber 1 (should have fewer messages)
python3 analyze_logs.py logs_spatial/sub1.jsonl

# Compare message counts
echo "Normal MQTT Sub1:" && grep -c "RECEIVE" logs/sub1.jsonl
echo "Spatial MQTT Sub1:" && grep -c "RECEIVE" logs_spatial/sub1.jsonl
```

### Convert to CSV for comparison:

```bash
python3 logs_to_csv.py logs/pub1.jsonl normal_pub1.csv
python3 logs_to_csv.py logs_spatial/pub1.jsonl spatial_pub1.csv
```

---

## Troubleshooting

### Port conflicts
If port 1883 is already in use by normal MQTT:
- Spatial MQTT uses port 1884 (no conflict)
- Make sure normal MQTT is stopped: `docker-compose down`

### Container names colliding
Both setups use different container name prefixes:
- Normal: `mqtt-publisher-X`
- Spatial: `mqtt-spatial-publisher-X`

Can run simultaneously without conflicts.

### Verify spatial functionality
Check that Publisher 2 messages aren't received by subscribers:
```bash
grep "spatial-publisher-2" logs_spatial/sub1.jsonl
# Should return nothing or very few results
```

---

## Next Steps

1. **Run both setups** to generate baseline data
2. **Analyze the logs** with provided Python tools
3. **Compare metrics** like latency, throughput, filtering efficiency
4. **Extend the configuration** with custom spatial zones
5. **Implement spatial MQTT** in your application based on results

---

## References

- [Normal MQTT Testing](./QUICK_START_TESTING.md)
- [Installation Guide](./INSTALLATION.md)
- [Main README](./README.md)
