# 🚀 QUICK START: Dynamic MQTT Testing

## Your Test Case: 2 Publishers, 50 Subscribers, 100 Messages

### ⚡ TL;DR (Copy & Paste)

```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

# Step 1: Generate config
python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100

# Step 2: Clean logs
rm -rf logs && mkdir -p logs

# Step 3: Run test (~2-3 minutes)
docker-compose up

# Step 4: Stop and analyze
docker-compose down
python3 analyze_logs.py logs/pub1.jsonl
```

---

## 📊 Other Test Scenarios

| Name | Command | Duration | Notes |
|------|---------|----------|-------|
| **Light** | `python3 generate_compose.py -p 1 -s 10 -m 50` | ~1 min | Quick test |
| **Medium** | `python3 generate_compose.py -p 3 -s 30 -m 100` | ~2 min | Realistic |
| **Heavy** | `python3 generate_compose.py -p 5 -s 100 -m 500` | ~3 min | Stress test |
| **Your Case** | `python3 generate_compose.py -p 2 -s 50 -m 100` | ~2-3 min | Distributed |
| **Extreme** | `python3 generate_compose.py -p 10 -s 200 -m 1000` | ~1 min | Max load |

---

## 📈 Analysis Commands

```bash
# Analyze publisher 1
python3 analyze_logs.py logs/pub1.jsonl

# Analyze broker
python3 analyze_logs.py logs/broker.jsonl

# Analyze subscriber 1
python3 analyze_logs.py logs/sub1.jsonl

# Convert to CSV (for Excel/MATLAB)
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
python3 logs_to_csv.py logs/broker.jsonl logs/broker.csv
```

---

## 🎛️ Parameter Guide

```bash
python3 generate_compose.py \
  --publishers 2          # (1-10+) How many publishers
  --subscribers 50        # (1-500+) How many subscribers
  --messages 100          # (1-10000+) Messages per publisher
  --interval 1000         # (50-10000 ms) Delay between messages
```

**Total messages delivered = publishers × subscribers × messages**

Your case: 2 × 50 × 100 = **10,000 message deliveries**

---

## ✅ What Happens

1. **Generator creates** → `docker-compose.yml` with your config
2. **Docker starts** → 1 broker + 2 publishers + 50 subscribers
3. **Publishers send** → 100 messages each to `test/pub{N}/data`
4. **Subscribers receive** → All messages from `test/+/data`
5. **Logging occurs** → Each component logs to `logs/{component}.jsonl`
6. **Test completes** → Publishers exit after 100 messages
7. **Analyze results** → Python tools process the logs

---

## 📂 Output Files

After test completes:
```
logs/
├── broker.jsonl          # Broker events
├── pub1.jsonl            # Publisher 1 events
├── pub2.jsonl            # Publisher 2 events
├── sub1.jsonl            # Subscriber 1 events
├── sub2.jsonl            # Subscriber 2 events
├── ...
└── sub50.jsonl           # Subscriber 50 events
```

Each file contains JSON lines like:
```json
{"timestamp":"2025-11-14T10:30:45.123Z","unix_timestamp":1731578445123,"uptime_ms":5123,"component":"PUB1","type":"PUBLISH","data":{...}}
```

---

## 🔍 Quick Monitoring

```bash
# Watch log file growth (while test is running)
watch -n 1 'wc -l logs/*.jsonl'

# Check container status
docker ps

# View container logs
docker logs mqtt-publisher-1
docker logs mqtt-subscriber-1
```

---

## 🛑 Stop Everything

```bash
# Stop all containers
docker-compose down

# Remove all volumes (clean slate)
docker-compose down -v

# Clean logs
rm -rf logs/*
```

---

## 💡 Pro Tips

1. **First time?** Start with light load: `-p 1 -s 10 -m 50`
2. **Monitor in real-time:** Open second terminal with `watch -n 1 'wc -l logs/*.jsonl'`
3. **Save results:** Rename logs before next test: `mv logs logs_test1`
4. **Convert all at once:**
   ```bash
   for f in logs/*.jsonl; do python3 logs_to_csv.py "$f" "${f%.jsonl}.csv"; done
   ```
5. **Check memory usage:** `docker stats` while test is running

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Port 1883 in use | `docker-compose down -v && docker rm -f $(docker ps -a -q)` |
| Permission denied | `chmod 777 logs` |
| Container crashes | `docker logs mqtt-publisher-1` |
| Logs empty | Check `lib/logger.js` exists: `ls lib/logger.js` |
| Test too slow | Reduce `--interval` (default 1000ms) |
| Test too fast | Increase `--interval` |
| Out of memory | Reduce `--subscribers` or `--messages` |

---

## 📚 Full Documentation

See `TESTING_GUIDE.md` for:
- Detailed explanations
- Custom Python analysis examples
- Excel/MATLAB integration
- Performance monitoring
- Advanced troubleshooting
- Comparison testing

---

## 🗺️ Spatial MQTT Testing

For **location-aware pub/sub** testing (spatial filtering, coordinates, zones):

See **[SPATIAL_MQTT_TESTING.md](./SPATIAL_MQTT_TESTING.md)** for:
- Running spatial MQTT setup with `docker-compose.spatial.yml`
- Comparing normal vs spatial MQTT performance
- Understanding spatial subscriptions and zones
- Analyzing spatial filtering efficiency

```bash
# Run spatial MQTT test in parallel with normal MQTT for comparison
docker-compose -f docker-compose.spatial.yml up
```

---

## 🎯 Expected Results (2P/50S/100M)

```
✓ Broker:         1 service
✓ Publishers:     2 services (200 total messages)
✓ Subscribers:    50 services (10,000 message deliveries)
✓ Test duration:  ~2-3 minutes
✓ Memory/service: 30-50 MB
✓ Log file size:  5-10 MB
✓ Latency:        50-200 ms (first message)
```

---

**Ready to test?** Run this:
```bash
python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100 && docker-compose up
```
