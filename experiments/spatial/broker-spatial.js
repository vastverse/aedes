#!/usr/bin/env node

/**
 * Aedes MQTT Broker with VAST.js Spatial Pub/Sub
 * Enables coordinate-based filtering and spatial subscriptions
 */

const Aedes = require('../../aedes.js');
const net = require('net');
const Logger = require('../../lib/logger.js');

// Initialize logger
const logger = new Logger({component: 'BROKER-SPATIAL'});

// VAST configuration for spatial pub/sub
const vastConfig = {
  VAST: true,              // Enable VAST.js spatial matching
  VASTGateway: true,       // Enable gateway mode
  VASTx: 50,               // Initial X coordinate
  VASTy: 50,               // Initial Y coordinate
  VASTradius: 100,         // AOI radius
  VASTport: 37777,         // VAST overlay port
  MQTTport: 1883           // MQTT broker port
};

logger.logInfo('Creating VAST-enabled Aedes broker', vastConfig);

// Create broker instance with VAST configuration
const broker = new Aedes(vastConfig);

// Tracking variables
let connectedClients = 0;
let totalPublished = 0;

logger.logInfo('Aedes MQTT Broker with VAST.js starting', {port: 1883});

// Track client connections
broker.on('clientConnect', function(client) {
  connectedClients++;
  logger.logConnection(client.id, 'CONNECT', connectedClients);
});

// Track client disconnections
broker.on('clientDisconnect', function(client) {
  connectedClients--;
  logger.logConnection(client.id, 'DISCONNECT', connectedClients);
});

// Track published messages
broker.on('publish', function(packet, client) {
  totalPublished++;
  const payload = packet.payload ? packet.payload.toString() : '';
  logger.logPublish(totalPublished, packet.topic, payload, client ? client.id : 'system');
});

// Track subscriptions
broker.on('subscribe', function(subscriptions, client) {
  const topics = subscriptions.map(function(s) { return s.topic; });
  logger.logSubscription(client.id, topics, 'SUBSCRIBE');
});

// Start listening
net.createServer(broker.handle.bind(broker)).listen(1883, function() {
  logger.logInfo('Spatial broker listening', {
    port: 1883,
    vast_enabled: true,
    vast_port: vastConfig.VASTport
  });
});

// Log periodic statistics
setInterval(function() {
  const os = require('os');
  const usedMem = (os.totalmem() - os.freemem()) / 1024 / 1024;
  const totalMem = os.totalmem() / 1024 / 1024;
  logger.logStats({
    connected_clients: connectedClients,
    total_published: totalPublished,
    memory_used_mb: Math.round(usedMem),
    memory_total_mb: Math.round(totalMem),
    uptime_seconds: Math.floor(process.uptime()),
    vast_enabled: true
  });
}, 10000);

// Handle graceful shutdown
process.on('SIGINT', function() {
  logger.logInfo('Spatial broker shutting down', {signal: 'SIGINT'});
  broker.close(function() {
    process.exit(0);
  });
});

process.on('SIGTERM', function() {
  logger.logInfo('Spatial broker shutting down', {signal: 'SIGTERM'});
  broker.close(function() {
    process.exit(0);
  });
});
