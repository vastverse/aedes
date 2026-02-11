#!/usr/bin/env node

/**
 * Aedes MQTT Broker with structured logging
 * Simple startup script for Docker containers
 */

const Aedes = require('../../aedes.js');
const net = require('net');
const Logger = require('../../lib/logger.js');

// Initialize logger
const logger = new Logger({component: 'BROKER'});

// Create broker instance using the Aedes constructor
const broker = new Aedes();

// Tracking variables
let connectedClients = 0;
let totalPublished = 0;

logger.logInfo('Aedes MQTT Broker starting', {port: 1883});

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
  logger.logInfo('Broker listening', {port: 1883});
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
    uptime_seconds: Math.floor(process.uptime())
  });
}, 10000);

// Handle graceful shutdown
process.on('SIGINT', function() {
  logger.logInfo('Broker shutting down', {signal: 'SIGINT'});
  broker.close(function() {
    process.exit(0);
  });
});

process.on('SIGTERM', function() {
  logger.logInfo('Broker shutting down', {signal: 'SIGTERM'});
  broker.close(function() {
    process.exit(0);
  });
});
