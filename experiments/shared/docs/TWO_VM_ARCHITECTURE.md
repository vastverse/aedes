# Two-VM Azure MQTT Broker Architecture

## Deployment Summary

Successfully deployed a two-VM architecture with dedicated VMs for normal and spatial MQTT brokers.

## Architecture Overview

```
┌─────────────────────────────────────────┐
│  Azure Resource Group: mqtt-broker-rg   │
└─────────────────────────────────────────┘
            │
            ├─────────────────────────────────────────┐
            │                                         │
┌───────────▼──────────────┐         ┌───────────────▼───────────┐
│   VM 1: mqtt-broker-vm   │         │  VM 2: mqtt-spatial-vm    │
│   IP: 4.221.224.138      │         │  IP: 102.37.63.42         │
│   Size: Standard_B2s     │         │  Size: Standard_B2s       │
│   OS: Ubuntu 22.04       │         │  OS: Ubuntu 22.04         │
└──────────────────────────┘         └───────────────────────────┘
            │                                         │
            │                                         │
┌───────────▼──────────────┐         ┌───────────────▼───────────┐
│  Container:              │         │  Container:               │
│  aedes-broker-normal     │         │  aedes-broker-spatial     │
│  ─────────────────────   │         │  ─────────────────────    │
│  Image: aedes-mqtt:broker│         │  Image: aedes-mqtt:spatial│
│  Port: 1883 (MQTT)       │         │  Ports: 1883 (MQTT)       │
│  VAST: Disabled          │         │         37777 (VAST)      │
│                          │         │  VAST: Enabled            │
└──────────────────────────┘         └───────────────────────────┘
```

## VM Details

### VM 1: Normal MQTT Broker
- **Name**: `mqtt-broker-vm`
- **Public IP**: `4.221.224.138`
- **Location**: South Africa North
- **Size**: Standard_B2s (2 vCPUs, 4GB RAM)
- **Ports**: 1883 (MQTT)
- **Container**: `aedes-broker-normal`
- **Status**: ✅ Running
- **Purpose**: Standard MQTT pub/sub without spatial filtering

### VM 2: Spatial MQTT Broker
- **Name**: `mqtt-spatial-vm`
- **Public IP**: `102.37.63.42`
- **Location**: South Africa North
- **Size**: Standard_B2s (2 vCPUs, 4GB RAM)
- **Ports**: 1883 (MQTT), 37777 (VAST overlay)
- **Container**: `aedes-broker-spatial`
- **Status**: ✅ Running
- **Purpose**: Spatial MQTT with VAST.js coordinate-based filtering

## Key Features

### Normal Broker (VM 1)
- Standard MQTT v3.1.1/v5.0 protocol
- Topic-based pub/sub
- No spatial filtering
- Lower overhead
- Port: 1883

### Spatial Broker (VM 2)
- VAST.js-enabled spatial matching
- VON (Voronoi Overlay Network) peer at (50,50) radius 100
- Coordinate-based message filtering
- Supports spatial topics: `sp: <{"x":X,"y":Y,"radius":R,"channel":C}>`
- MQTT authentication fix applied (handles undefined passwords)
- Ports: 1883 (MQTT), 37777 (VAST overlay)

## Client Configuration

### Environment Files

**`.env.normal`** - For normal broker tests:
```
MQTT_BROKER_HOST=4.221.224.138
```

**`.env.spatial`** - For spatial broker tests:
```
MQTT_BROKER_HOST=102.37.63.42
```

### Testing Commands

**Test Normal Broker:**
```bash
cd remote-testing/clients
cp .env.normal .env
docker compose -f docker-compose.clients.yml up
```

**Test Spatial Broker:**
```bash
cd remote-testing/clients
cp .env.spatial .env
docker compose -f docker-compose.clients-spatial.yml up
```

## Advantages of Two-VM Architecture

1. ✅ **No Port Conflicts** - Both brokers run on native port 1883 simultaneously
2. ✅ **Independent Scaling** - Scale each broker based on workload
3. ✅ **Isolated Testing** - Test both brokers concurrently
4. ✅ **Performance Comparison** - Real-time A/B testing capability
5. ✅ **Resource Isolation** - CPU/memory usage doesn't interfere between brokers
6. ✅ **Clean Architecture** - Clear separation of concerns
7. ✅ **Production-Ready** - Can run both services 24/7

## Connection Details

### Normal Broker
```javascript
mqtt://4.221.224.138:1883
```

### Spatial Broker
```javascript
mqtt://102.37.63.42:1883
```

## Management Commands

### SSH Access
```bash
# Normal broker VM
ssh -i ~/.ssh/id_rsa azureuser@4.221.224.138

# Spatial broker VM
ssh -i ~/.ssh/id_rsa azureuser@102.37.63.42
```

### Docker Container Management
```bash
# Check broker status
docker ps
docker logs aedes-broker-normal    # On VM 1
docker logs aedes-broker-spatial   # On VM 2

# Restart brokers
docker restart aedes-broker-normal
docker restart aedes-broker-spatial

# Stop brokers
docker stop aedes-broker-normal
docker stop aedes-broker-spatial
```

### Download Logs
```bash
# Normal broker logs
ssh -i ~/.ssh/id_rsa azureuser@4.221.224.138 "docker logs aedes-broker-normal" > broker-logs/broker-normal.jsonl

# Spatial broker logs
ssh -i ~/.ssh/id_rsa azureuser@102.37.63.42 "docker logs aedes-broker-spatial" > broker-logs/broker-spatial.jsonl
```

## Cost Optimization

Both VMs are Standard_B2s (burstable) instances:
- **Cost**: ~$0.04/hour per VM = ~$0.08/hour total
- **Monthly**: ~$60/month for both VMs running 24/7
- **Can stop VMs when not testing** to save costs

Stop VMs:
```bash
az vm deallocate --resource-group mqtt-broker-rg --name mqtt-broker-vm
az vm deallocate --resource-group mqtt-broker-rg --name mqtt-spatial-vm
```

Start VMs:
```bash
az vm start --resource-group mqtt-broker-rg --name mqtt-broker-vm
az vm start --resource-group mqtt-broker-rg --name mqtt-spatial-vm
```

## Performance Baseline

### Normal Broker (Previous Test)
- Messages routed: 204
- Throughput: ~2 msg/sec
- Delivery rate: 100%
- No filtering overhead

### Spatial Broker (Previous Test)
- Messages routed: 217
- Spatial filtering: ✅ Working
- Publisher 1 (20,20): Received by subscribers at (30,30)
- Publisher 2 (80,80): Filtered out (distance > radius)
- Message reduction: ~50% through spatial filtering

## Next Steps

1. Run parallel tests on both brokers
2. Compare performance metrics
3. Analyze spatial filtering efficiency
4. Monitor resource usage on both VMs
5. Optimize VAST.js parameters if needed

## Deployment Date

Created: December 5, 2025
