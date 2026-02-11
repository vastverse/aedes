# Remote MQTT Testing Setup

This directory contains Docker Compose configurations for deploying brokers on remote servers (e.g., Azure) and running test clients that connect to those remote brokers.

## Directory Structure

```
remote-testing/
├── brokers/              # Deploy these on your server (Azure VM)
│   ├── docker-compose.broker-normal.yml
│   └── docker-compose.broker-spatial.yml
├── clients/              # Run these from your local machine or test environment
│   ├── docker-compose.clients-normal.yml
│   └── docker-compose.clients-spatial.yml
├── remote-logs/          # Client test logs (publishers/subscribers connecting to remote broker)
└── broker-logs/          # Broker-side logs (from Azure VM broker for post-processing)
```

**Logging Architecture:**
- `remote-logs/` - Contains logs from test clients running on your local machine
- `broker-logs/` - Contains logs from the broker running on Azure VM (includes all publish, subscribe, connect, disconnect events)
- Both brokers automatically log all MQTT events in JSON format for post-processing analysis

---

## Part 1: Deploy Brokers on Server (Azure)

### Option A: Normal MQTT Broker

**On your Azure VM:**

```bash
cd remote-testing/brokers

# Build and start normal broker
docker compose -f docker-compose.broker-normal.yml up -d

# Check status
docker compose -f docker-compose.broker-normal.yml ps

# View logs
docker compose -f docker-compose.broker-normal.yml logs -f
```

**Ports exposed:** `1883` (MQTT)

### Option B: Spatial MQTT Broker (with VAST.js)

**On your Azure VM:**

```bash
cd remote-testing/brokers

# Build and start spatial broker
docker compose -f docker-compose.broker-spatial.yml up -d

# Check status
docker compose -f docker-compose.broker-spatial.yml ps

# View logs
docker compose -f docker-compose.broker-spatial.yml logs -f
```

**Ports exposed:** `1883` (MQTT), `37777` (VAST overlay)

### Azure VM Configuration

**1. Open firewall ports:**

```bash
# For normal broker
sudo ufw allow 1883/tcp

# For spatial broker (also need VAST port)
sudo ufw allow 1883/tcp
sudo ufw allow 37777/tcp
```

**2. Azure Portal - Network Security Group:**

Add inbound rules:
- Port `1883` (MQTT)
- Port `37777` (VAST - spatial only)

**3. Get your VM's public IP:**

```bash
# On Azure VM
curl ifconfig.me

# Or from Azure Portal: VM > Overview > Public IP address
```

---

## Part 2: Run Test Clients from Local Machine

### Setup

**Set your broker's IP address:**

```bash
# Replace with your Azure VM's public IP
export MQTT_BROKER_HOST=20.123.45.67
```

Or create a `.env` file:

```bash
cd remote-testing/clients
echo "MQTT_BROKER_HOST=20.123.45.67" > .env
```

### Test Normal MQTT Broker

```bash
cd remote-testing/clients

# Clean logs
rm -rf ../remote-logs && mkdir -p ../remote-logs

# Run test clients (2 publishers, 2 subscribers)
docker compose -f docker-compose.clients-normal.yml up

# Watch results in another terminal
while true; do clear; wc -l ../remote-logs/*.jsonl 2>/dev/null; sleep 1; done
```

### Test Spatial MQTT Broker

```bash
cd remote-testing/clients

# Clean logs
rm -rf ../remote-logs && mkdir -p ../remote-logs

# Run spatial test clients
docker compose -f docker-compose.clients-spatial.yml up

# Watch results
while true; do clear; wc -l ../remote-logs/*.jsonl 2>/dev/null; sleep 1; done
```

### Stop Test Clients

```bash
# Normal clients
docker compose -f docker-compose.clients-normal.yml down

# Spatial clients
docker compose -f docker-compose.clients-spatial.yml down
```

---

## Part 3: Analyze Results

After tests complete:

```bash
cd remote-testing

# Analyze client logs (from local machine)
python3 ../analyze_logs.py remote-logs/pub1.jsonl
python3 ../analyze_logs.py remote-logs/sub1.jsonl

# Convert to CSV
python3 ../logs_to_csv.py remote-logs/pub1.jsonl remote-logs/pub1.csv

# Check all client log files
ls -lh remote-logs/
```

### Analyze Broker Logs (Post-Processing)

The broker logs all MQTT events to `broker-logs/` for detailed post-processing:

```bash
# After copying broker logs from Azure VM
cd remote-testing

# Analyze broker-side events
python3 ../analyze_logs.py broker-logs/broker.jsonl

# Events logged by broker:
# - CLIENT_CONNECT: When clients connect with connection count
# - CLIENT_DISCONNECT: When clients disconnect
# - PUBLISH: All published messages with topic, payload, client ID
# - SUBSCRIBE: All subscription requests with topics
# - STATS: Periodic statistics (every 10s): clients, messages, memory, uptime
```

### Copy Broker Logs from Azure VM

```bash
# From your local machine
scp -i ~/.ssh/id_rsa azureuser@<BROKER_IP>:~/broker-logs/*.jsonl remote-testing/broker-logs/

# Or if you mounted logs directly
# The logs will be in remote-testing/broker-logs/ if you set up volume correctly
```

---

## Architecture

### Normal MQTT Setup

```
┌─────────────────────┐
│   Azure VM          │
│                     │
│  ┌──────────────┐   │
│  │ Normal Broker│   │ :1883
│  │  (Aedes)     │◄──┼─────────┐
│  └──────────────┘   │         │
└─────────────────────┘         │
                                │
                    ┌───────────┴──────────┐
                    │                      │
              ┌─────▼─────┐          ┌────▼────┐
              │Publisher 1│          │  Sub 1  │
              │Publisher 2│          │  Sub 2  │
              └───────────┘          └─────────┘
                 (Local)               (Local)
```

### Spatial MQTT Setup

```
┌─────────────────────┐
│   Azure VM          │
│                     │
│  ┌──────────────┐   │
│  │Spatial Broker│   │ :1883 (MQTT)
│  │ + VAST.js    │◄──┼─────────┐
│  └──────────────┘   │ :37777  │
└─────────────────────┘  (VAST) │
                                │
                    ┌───────────┴──────────┐
                    │                      │
              ┌─────▼──────┐         ┌────▼─────┐
              │Spatial Pub │         │Spatial   │
              │ (x:20,y:20)│         │Sub       │
              │ (x:80,y:80)│         │(x:30,y:30│
              └────────────┘         │ r:40)    │
                 (Local)             └──────────┘
                                      (Local)
```

---

## Scaling Tests

### More Clients

Edit the client compose files to add more publishers/subscribers, or use the generator:

```bash
# Generate custom test
cd ../
python3 generate_compose.py --publishers 5 --subscribers 20 --messages 100

# Modify generated docker-compose.yml to connect to remote broker
# Add environment variable: MQTT_HOST=${MQTT_BROKER_HOST:-localhost}
```

### Multiple Test Machines

Run client compose files from multiple machines simultaneously:

```bash
# Machine 1
export MQTT_BROKER_HOST=20.123.45.67
docker compose -f docker-compose.clients-normal.yml up

# Machine 2
export MQTT_BROKER_HOST=20.123.45.67
docker compose -f docker-compose.clients-normal.yml up

# Machine 3
export MQTT_BROKER_HOST=20.123.45.67
docker compose -f docker-compose.clients-normal.yml up
```

---

## Troubleshooting

### Can't connect to broker

```bash
# Test connectivity from local machine
nc -zv 20.123.45.67 1883

# Or with telnet
telnet 20.123.45.67 1883
```

### Check broker status on server

```bash
# SSH to server
ssh user@20.123.45.67

# Check if broker is running
docker ps

# Check logs
docker logs aedes-broker-normal
```

### Firewall issues

```bash
# On Azure VM - check UFW status
sudo ufw status

# Check if port is listening
sudo netstat -tlnp | grep 1883
```

### Check Azure NSG rules

In Azure Portal:
1. Go to your VM
2. Networking → Network Security Group
3. Verify inbound rule for port 1883 exists

---

## Broker Logging Features

The broker automatically logs all MQTT events in JSON format to `/app/logs/broker.jsonl` (mounted to `broker-logs/` locally).

**Events logged:**

1. **CLIENT_CONNECT** - When a client connects
   ```json
   {"timestamp":"2024-12-02T...", "component":"BROKER", "event":"CLIENT_CONNECT", "client_id":"...", "clients":5}
   ```

2. **CLIENT_DISCONNECT** - When a client disconnects
   ```json
   {"timestamp":"2024-12-02T...", "component":"BROKER", "event":"CLIENT_DISCONNECT", "client_id":"...", "clients":4}
   ```

3. **PUBLISH** - Every message published through broker
   ```json
   {"timestamp":"2024-12-02T...", "component":"BROKER", "event":"PUBLISH", "msg_num":123, "topic":"test/data", "payload":"...", "client_id":"pub1"}
   ```

4. **SUBSCRIBE** - When clients subscribe to topics
   ```json
   {"timestamp":"2024-12-02T...", "component":"BROKER", "event":"SUBSCRIBE", "client_id":"sub1", "topics":["test/+/data"]}
   ```

5. **STATS** - Periodic statistics (every 10 seconds)
   ```json
   {"timestamp":"2024-12-02T...", "component":"BROKER", "event":"STATS", "connected_clients":10, "total_published":5000, "memory_used_mb":45, "memory_total_mb":4096, "uptime_seconds":120}
   ```

**Use cases for broker logs:**
- Verify message delivery at broker level
- Track connection patterns and lifecycle
- Monitor broker performance (memory, message throughput)
- Correlate client logs with broker-side events
- Debug message routing issues
- Analyze publish/subscribe patterns
- Performance benchmarking and optimization

---

## Production Considerations

### Security

1. **Add authentication** - modify broker to require credentials
2. **Use TLS/SSL** - encrypt MQTT connections
3. **Restrict source IPs** - limit who can connect
4. **Use private networks** - Azure VNet, VPN

### Monitoring

```bash
# Check broker resource usage
docker stats aedes-broker-normal

# Monitor on Azure
az vm show --resource-group myResourceGroup --name myVM --show-details
```

### Persistence

Broker data is stored in Docker volumes:
- `broker-data` (normal)
- `broker-data-spatial` (spatial)

```bash
# Backup data
docker run --rm -v broker-data:/data -v $(pwd):/backup alpine tar czf /backup/broker-backup.tar.gz /data

# Restore data
docker run --rm -v broker-data:/data -v $(pwd):/backup alpine tar xzf /backup/broker-backup.tar.gz -C /
```

---

## Quick Reference

| Task | Command |
|------|---------|
| Deploy normal broker | `docker compose -f brokers/docker-compose.broker-normal.yml up -d` |
| Deploy spatial broker | `docker compose -f brokers/docker-compose.broker-spatial.yml up -d` |
| Test normal broker | `export MQTT_BROKER_HOST=<IP>; docker compose -f clients/docker-compose.clients-normal.yml up` |
| Test spatial broker | `export MQTT_BROKER_HOST=<IP>; docker compose -f clients/docker-compose.clients-spatial.yml up` |
| Stop broker | `docker compose -f brokers/docker-compose.broker-*.yml down` |
| Stop clients | `docker compose -f clients/docker-compose.clients-*.yml down` |
| View broker logs | `docker logs -f aedes-broker-normal` |
| Check connectivity | `nc -zv <IP> 1883` |
