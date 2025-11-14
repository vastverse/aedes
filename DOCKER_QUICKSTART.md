# Aedes MQTT Docker Quick Start

## 🚀 Quick Start (30 seconds)

```bash
# Make the script executable
chmod +x docker-run.sh

# Start single instance (broker + 1 pub + 1 sub)
./docker-run.sh single

# View logs in another terminal
./docker-run.sh logs single
```

## 📊 Metrics & Monitoring

The setup now includes **structured JSON logging** that you can process with Python, MATLAB, or other tools:

### Log Format (JSON Lines)
Each log entry is valid JSON on a single line:
```json
{"timestamp":"2025-11-14T10:30:45.123Z","unix_timestamp":1731500445123,"uptime_ms":2000,"component":"PUB1","type":"PUBLISH","data":{"message_number":1,"topic":"test/channel1","payload":"Spatial MQTT #1 from publisher1","payload_length":39,"client_id":"pub1"}}
{"timestamp":"2025-11-14T10:30:45.456Z","unix_timestamp":1731500445456,"uptime_ms":2200,"component":"SUB1","type":"RECEIVE","data":{"message_number":1,"topic":"test/channel1","message":"Spatial MQTT #1 from publisher1","message_length":39}}
{"timestamp":"2025-11-14T10:30:45.789Z","unix_timestamp":1731500445789,"uptime_ms":2500,"component":"PUB1","type":"MEMORY","data":{"free_mb":156,"total_mb":512,"used_mb":356,"usage_percent":69}}
```

### Log Types Available:
- **PUBLISH** - Message published with topic, payload, client
- **RECEIVE** - Message received with topic and content
- **MEMORY** - Free/total/used memory and usage percentage
- **CONNECTION** - Client connect/disconnect events
- **SUBSCRIPTION** - Subscribe/unsubscribe events
- **STATS** - Periodic aggregate statistics
- **ERROR** - Error events
- **INFO** - Informational messages

### Processing Logs with Python

**1. Convert JSON to CSV:**
```bash
python3 logs_to_csv.py logs/broker.jsonl logs/broker.csv
python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv
python3 logs_to_csv.py logs/sub1.jsonl logs/sub1.csv
```

**2. Analyze logs:**
```bash
python3 analyze_logs.py logs/pub1.jsonl
python3 analyze_logs.py logs/broker.csv
```

The analysis script generates:
- Statistical summaries (message counts, rates, memory usage)
- Graphs (throughput over time, memory usage)
- Data exports

**3. Custom Python analysis:**
```python
import json
import pandas as pd

# Load JSON logs
logs = []
with open('logs/pub1.jsonl', 'r') as f:
    for line in f:
        logs.append(json.loads(line))

df = pd.DataFrame(logs)
df['timestamp'] = pd.to_datetime(df['timestamp'])

# Filter by type
publishes = df[df['type'] == 'PUBLISH']
memory = df[df['type'] == 'MEMORY']

# Analyze
print(f"Total messages: {len(publishes)}")
print(f"Avg memory used: {memory['data'].apply(lambda x: x['used_mb']).mean():.1f} MB")
```

## 📦 Setup Options

### Option 1: Single Instance
Perfect for testing and development. Runs:
- 1 Aedes MQTT Broker (port 1883)
- 1 Publisher (sends messages every 1 second)
- 1 Subscriber (listens to all messages)

```bash
./docker-run.sh single
```

**Try it:**
```bash
# Terminal 1: Start services
./docker-run.sh single

# Terminal 2: Watch logs
./docker-run.sh logs single

# Terminal 3: Interact with broker
docker exec mqtt-publisher-1 docker logs -f
```

### Option 2: Multi-Instance
Simulates a distributed system with 3 publishers and 3 subscribers:

```bash
./docker-run.sh multi
```

**Services:**
- **Broker**: Central MQTT server
- **Publishers** (3 instances):
  - pub1: publishes to `spatial/pub1` every 2 seconds
  - pub2: publishes to `spatial/pub2` every 2.5 seconds
  - pub3: publishes to `spatial/pub3` every 3 seconds
- **Subscribers** (3 instances):
  - sub1: listens to all publishers (`spatial/+`)
  - sub2: listens to pub1 and pub2 only
  - sub3: listens to all topics (`#`)

## 🛑 Stop Services

```bash
./docker-run.sh stop
```

## 📊 View Logs

```bash
# Single instance
./docker-run.sh logs single

# Multi instance
./docker-run.sh logs multi

# Specific container
docker logs -f aedes-broker
docker logs -f mqtt-publisher-1
docker logs -f mqtt-subscriber-1
```

## 🖥️ Raspberry Pi Deployment

### Install Docker on Raspberry Pi

```bash
# SSH into your Raspberry Pi
ssh pi@raspberrypi.local

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group (optional)
sudo usermod -aG docker $USER
newgrp docker

# Install Docker Compose
sudo apt-get install -y python3-pip
sudo pip3 install docker-compose
```

### Deploy Aedes

```bash
# Clone or copy the aedes project
git clone <your-repo> aedes
cd aedes
chmod +x docker-run.sh

# Run single instance (light on resources)
./docker-run.sh single

# Or multi-instance
./docker-run.sh multi
```

### Multi-Raspberry Pi Setup

For a cluster of Raspberry Pis:

**Pi 1 (Broker):**
```bash
docker run -d --name aedes-broker \
  -p 1883:1883 \
  aedes-mqtt:broker
```

**Pi 2, 3, 4... (Publishers/Subscribers):**
```bash
# Replace <pi1-ip> with Broker Pi's IP address
docker run -d --name mqtt-pub \
  -e MQTT_HOST=<pi1-ip> \
  aedes-mqtt:publisher

docker run -d --name mqtt-sub \
  -e MQTT_HOST=<pi1-ip> \
  aedes-mqtt:subscriber
```

## 📋 Commands Reference

| Command | What it does |
|---------|------------|
| `./docker-run.sh build` | Build Docker images only |
| `./docker-run.sh single` | Start single instance (build + run) |
| `./docker-run.sh multi` | Start multi-instance (build + run) |
| `./docker-run.sh stop` | Stop all containers |
| `./docker-run.sh logs [single\|multi]` | View logs |
| `./docker-run.sh status` | Show container status |
| `./docker-run.sh help` | Show help |

## 🔧 Manual Docker Commands

```bash
# Build images
docker build -t aedes-mqtt:broker -f Dockerfile .
docker build -t aedes-mqtt:publisher -f Dockerfile.pub .
docker build -t aedes-mqtt:subscriber -f Dockerfile.sub .

# Run with compose
docker-compose -f docker-compose.yml up -d         # single
docker-compose -f docker-compose.multi.yml up -d   # multi

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🌐 Connect External MQTT Clients

From your development machine (not in Docker):

```javascript
// Connect to broker on localhost:1883
var mqtt = require('mqtt');
var client = mqtt.connect('mqtt://localhost:1883');

// Subscribe to messages
client.subscribe('test/+', function(err) {
  if (!err) console.log('Subscribed!');
});

// Listen for messages
client.on('message', function(topic, message) {
  console.log(topic, message.toString());
});

// Publish messages
client.publish('test/hello', 'Hello MQTT!');
```

Or use MQTT CLI tools:
```bash
# View all messages
mqtt sub -h localhost -p 1883 -t '#'

# Publish a message
mqtt pub -h localhost -p 1883 -t 'test/hello' -m 'Hello World'
```

## 🐛 Troubleshooting

**Port already in use (1883)?**
```bash
# Find what's using the port
lsof -i :1883

# Use a different port (modify docker-compose.yml)
ports:
  - "1884:1883"
```

**Containers not communicating?**
```bash
# Check network
docker network inspect mqtt-network

# Restart services
./docker-run.sh stop
./docker-run.sh single
```

**High resource usage on Raspberry Pi?**
- Reduce message frequency (increase interval in compose files)
- Limit number of containers
- Monitor with: `docker stats`

**Logs not appearing in files?**
```bash
# Check if logs directory exists
ls -la logs/

# Create logs directory if missing
mkdir -p logs

# Verify volume mount worked
docker exec aedes-broker ls -la /app/logs

# Check file permissions
chmod 777 logs/
```

**Python analysis not working?**
```bash
# Install required packages
pip3 install pandas matplotlib numpy

# Or use conda
conda install pandas matplotlib numpy
```

## 📚 Files Included

- `Dockerfile` - Broker image
- `Dockerfile.pub` - Publisher image
- `Dockerfile.sub` - Subscriber image
- `docker-compose.yml` - Single instance setup
- `docker-compose.multi.yml` - Multi-instance setup
- `docker-run.sh` - Helper script
- `DOCKER_SETUP.md` - Detailed documentation

## 🔗 More Information

See `DOCKER_SETUP.md` for detailed documentation, including:
- Complete networking setup
- TLS/SSL configuration
- Performance tuning
- Persistent storage
- And more...

## 📝 Notes

- All containers are on the same Docker network (`mqtt-network`)
- Broker listens on port 1883 (internal and external)
- Messages are ephemeral (not persisted by default)
- For production, consider adding authentication and TLS
