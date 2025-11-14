# Aedes MQTT Docker Setup Guide

This guide explains how to run Aedes MQTT broker with pub/sub examples in Docker containers, including single instance and multi-instance setups suitable for Raspberry Pi deployments.

## Quick Start

### Prerequisites
- Docker & Docker Compose installed
- macOS, Linux, or Windows (with Docker Desktop)
- For Raspberry Pi: Docker for ARM architecture

### Option 1: Single Instance (Broker + 1 Publisher + 1 Subscriber)

```bash
# Make script executable
chmod +x docker-run.sh

# Run single instance
./docker-run.sh single

# View logs
./docker-run.sh logs single
```

This starts:
- **Aedes MQTT Broker** on port 1883
- **Publisher** sending messages to `test/channel1`
- **Subscriber** listening to `test/+`

### Option 2: Multi-Instance (Broker + 3 Publishers + 3 Subscribers)

```bash
# Run multi-instance setup
./docker-run.sh multi

# View logs
./docker-run.sh logs multi
```

This starts:
- **Aedes MQTT Broker** on port 1883
- **3 Publishers** (pub1, pub2, pub3) publishing to different topics
- **3 Subscribers** with different subscription patterns:
  - Sub1: listens to all spatial topics (`spatial/+`)
  - Sub2: listens to pub1 and pub2 only
  - Sub3: listens to all topics (`#`)

### Stop All Containers

```bash
./docker-run.sh stop
```

## Manual Docker Commands

### Build Images Individually

```bash
# Build broker image
docker build -t aedes-mqtt:broker -f Dockerfile .

# Build publisher image
docker build -t aedes-mqtt:publisher -f Dockerfile.pub .

# Build subscriber image
docker build -t aedes-mqtt:subscriber -f Dockerfile.sub .
```

### Run with Docker Compose

```bash
# Single instance
docker-compose -f docker-compose.yml up -d

# Multi-instance
docker-compose -f docker-compose.multi.yml up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Run Standalone Containers

```bash
# Create network
docker network create mqtt-network

# Run broker
docker run -d --name aedes-broker --network mqtt-network -p 1883:1883 aedes-mqtt:broker

# Run publisher
docker run -d --name mqtt-pub1 --network mqtt-network aedes-mqtt:publisher

# Run subscriber
docker run -d --name mqtt-sub1 --network mqtt-network aedes-mqtt:subscriber

# View logs
docker logs -f mqtt-pub1
docker logs -f mqtt-sub1
```

## Raspberry Pi Deployment

### Install Docker on Raspberry Pi

```bash
# Download and install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group (optional, avoids sudo)
sudo usermod -aG docker $USER
newgrp docker

# Install Docker Compose
sudo apt-get install -y python3-pip
sudo pip3 install docker-compose
```

### Deploy to Raspberry Pi

```bash
# Clone/copy the aedes project to Raspberry Pi
scp -r aedes-mqtt/ pi@raspberrypi.local:/home/pi/

# SSH into Raspberry Pi
ssh pi@raspberrypi.local

# Navigate to project
cd aedes-mqtt

# Make script executable
chmod +x docker-run.sh

# Run single instance
./docker-run.sh single

# Or run multi-instance for cluster
./docker-run.sh multi
```

### Multi-Raspberry Pi Cluster Setup

For deploying across multiple Raspberry Pis:

1. **On each Pi**, run Aedes broker independently:
```bash
# Pi 1 (Broker)
docker run -d --name aedes-broker -p 1883:1883 aedes-mqtt:broker

# Pi 2, 3, 4 (Publishers/Subscribers)
docker run -d --name mqtt-pub -e MQTT_HOST=<pi1-ip> aedes-mqtt:publisher
docker run -d --name mqtt-sub -e MQTT_HOST=<pi1-ip> aedes-mqtt:subscriber
```

2. **Or use Docker Swarm** for orchestration:
```bash
# Initialize swarm on one Pi (manager)
docker swarm init

# Join other Pis as workers
docker swarm join --token <token> <manager-ip>:2377

# Deploy stack
docker stack deploy -c docker-compose.multi.yml aedes
```

## File Structure

```
aedes/
├── Dockerfile              # Broker image
├── Dockerfile.pub          # Publisher image
├── Dockerfile.sub          # Subscriber image
├── docker-compose.yml      # Single instance compose
├── docker-compose.multi.yml # Multi-instance compose
├── docker-run.sh           # Helper script
└── DOCKER_SETUP.md        # This file
```

## Environment Variables

### Publisher
- `MQTT_HOST`: Broker hostname (default: localhost)
- `MQTT_PORT`: Broker port (default: 1883)
- `PUB_X`: X coordinate (default: 10)
- `PUB_Y`: Y coordinate (default: 10)
- `PUB_R`: Radius (default: 30)
- `PUB_RATE`: Message rate in ms (default: 1000)

### Subscriber
- `MQTT_HOST`: Broker hostname (default: localhost)
- `MQTT_PORT`: Broker port (default: 1883)

## Networking

### Docker Network (`mqtt-network`)
- All containers are on the same bridge network
- Containers can communicate via service names (e.g., `broker:1883`)
- Broker port 1883 is exposed to host

### External Connections
To connect from outside Docker:
```javascript
var mqtt = require('mqtt');
var client = mqtt.connect('mqtt://localhost:1883'); // or your machine IP
```

## Troubleshooting

### Broker not starting
```bash
# Check logs
docker logs aedes-broker

# Verify port availability
lsof -i :1883

# If port in use, kill process or use different port
docker run -p 1884:1883 aedes-mqtt:broker
```

### Publisher/Subscriber not connecting
```bash
# Verify broker is healthy
docker exec aedes-broker node -e "require('net').createConnection(1883, '127.0.0.1')"

# Check container networking
docker network inspect mqtt-network

# Verify container can reach broker
docker exec mqtt-pub1 ping broker
```

### Permission denied on docker-run.sh
```bash
chmod +x docker-run.sh
```

### High CPU/Memory usage
- Reduce message rate in docker-compose files
- Limit container resources in docker-compose:
```yaml
services:
  broker:
    deploy:
      resources:
        limits:
          cpus: '0.5'
          memory: 256M
```

## Performance Considerations

For Raspberry Pi with limited resources:

1. **Use Alpine Linux** (already in use - 18-alpine)
2. **Reduce message frequency** (increase intervals)
3. **Limit number of concurrent containers**
4. **Use volume mounts** for data persistence
5. **Monitor resource usage**:
```bash
docker stats
```

## Example Topics

The setup uses these topics:

**Single Instance:**
- `test/channel1` - Test channel
- `test/+` - Wildcard subscription

**Multi-Instance:**
- `spatial/pub1` - Publisher 1 messages
- `spatial/pub2` - Publisher 2 messages
- `spatial/pub3` - Publisher 3 messages
- `spatial/+` - All spatial publishers
- `#` - All topics

## Next Steps

1. Modify topics and message content as needed
2. Add authentication if deploying to production
3. Set up persistent storage for retained messages
4. Configure TLS/SSL for secure connections
5. Implement monitoring and logging

## References

- Aedes GitHub: https://github.com/aedes/aedes
- MQTT Specification: https://mqtt.org/
- Docker Documentation: https://docs.docker.com/
- Docker Compose: https://docs.docker.com/compose/
