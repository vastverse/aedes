#!/usr/bin/env node
const mqtt = require('mqtt');

// Read configuration from environment variables
const MQTT_HOST = process.env.MQTT_HOST || 'localhost';
const MQTT_PORT = process.env.MQTT_PORT || 1883;
const CLIENT_ID = process.env.CLIENT_ID || 'test-subscriber';
const TOPIC = process.env.TOPIC || 'test/messages';

console.log(JSON.stringify({
  timestamp: new Date().toISOString(),
  type: 'CONFIG',
  data: {
    mqtt_host: MQTT_HOST,
    mqtt_port: MQTT_PORT,
    client_id: CLIENT_ID,
    topic: TOPIC
  }
}));

// Connect to MQTT broker
const client = mqtt.connect(`mqtt://${MQTT_HOST}:${MQTT_PORT}`, {
  clientId: CLIENT_ID,
  clean: true,
  reconnectPeriod: 1000,
  connectTimeout: 30000
});

let messagesReceived = 0;

client.on('connect', () => {
  console.log(JSON.stringify({
    timestamp: new Date().toISOString(),
    type: 'CONNECT',
    client_id: CLIENT_ID,
    broker: `mqtt://${MQTT_HOST}:${MQTT_PORT}`
  }));

  // Subscribe to topic
  client.subscribe(TOPIC, { qos: 0 }, (err) => {
    if (err) {
      console.error(JSON.stringify({
        timestamp: new Date().toISOString(),
        type: 'ERROR',
        error: err.message
      }));
    } else {
      console.log(JSON.stringify({
        timestamp: new Date().toISOString(),
        type: 'SUBSCRIBE',
        topic: TOPIC
      }));
    }
  });
});

client.on('message', (topic, message) => {
  messagesReceived++;
  
  console.log(JSON.stringify({
    timestamp: new Date().toISOString(),
    type: 'RECEIVE',
    message_number: messagesReceived,
    topic: topic,
    payload_length: message.length
  }));
});

client.on('error', (err) => {
  console.error(JSON.stringify({
    timestamp: new Date().toISOString(),
    type: 'ERROR',
    error: err.message
  }));
});

client.on('close', () => {
  console.log(JSON.stringify({
    timestamp: new Date().toISOString(),
    type: 'DISCONNECT',
    total_received: messagesReceived
  }));
});

// Handle termination signals
process.on('SIGINT', () => {
  console.log(JSON.stringify({
    timestamp: new Date().toISOString(),
    type: 'SHUTDOWN',
    total_received: messagesReceived
  }));
  client.end();
  process.exit(0);
});

process.on('SIGTERM', () => {
  console.log(JSON.stringify({
    timestamp: new Date().toISOString(),
    type: 'SHUTDOWN',
    total_received: messagesReceived
  }));
  client.end();
  process.exit(0);
});
