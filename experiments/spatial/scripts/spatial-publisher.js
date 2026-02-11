#!/usr/bin/env node
const mqtt = require('mqtt');

// Read configuration from environment variables
const MQTT_HOST = process.env.MQTT_HOST || 'localhost';
const MQTT_PORT = process.env.MQTT_PORT || 1883;
const CLIENT_ID = process.env.CLIENT_ID || 'spatial-test-publisher';
const MESSAGE_COUNT = parseInt(process.env.MESSAGE_COUNT || '100');
const PUBLISH_INTERVAL = parseInt(process.env.PUBLISH_INTERVAL || '1000');
const X_COORD = parseFloat(process.env.X_COORD || '50');
const Y_COORD = parseFloat(process.env.Y_COORD || '50');
const RADIUS = parseFloat(process.env.RADIUS || '10');
const CHANNEL = parseInt(process.env.CHANNEL || '1');

const publishArea = { x: X_COORD, y: Y_COORD, radius: RADIUS, channel: CHANNEL };
const TOPIC = `sp: <${JSON.stringify(publishArea)}>`;

console.log(JSON.stringify({
  timestamp: new Date().toISOString(),
  type: 'CONFIG',
  data: {
    mqtt_host: MQTT_HOST,
    mqtt_port: MQTT_PORT,
    client_id: CLIENT_ID,
    message_count: MESSAGE_COUNT,
    publish_interval: PUBLISH_INTERVAL,
    location: publishArea,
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

let messagesSent = 0;
let intervalId = null;

client.on('connect', () => {
  console.log(JSON.stringify({
    timestamp: new Date().toISOString(),
    type: 'CONNECT',
    client_id: CLIENT_ID,
    broker: `mqtt://${MQTT_HOST}:${MQTT_PORT}`,
    location: publishArea
  }));

  // Start publishing messages
  intervalId = setInterval(() => {
    if (messagesSent >= MESSAGE_COUNT) {
      clearInterval(intervalId);
      
      console.log(JSON.stringify({
        timestamp: new Date().toISOString(),
        type: 'COMPLETE',
        total_published: messagesSent
      }));
      
      // Wait a bit before disconnecting
      setTimeout(() => {
        client.end();
        process.exit(0);
      }, 1000);
      
      return;
    }

    messagesSent++;
    const payload = JSON.stringify({
      publisher: CLIENT_ID,
      location: publishArea,
      message_number: messagesSent,
      timestamp: new Date().toISOString(),
      data: `Spatial message ${messagesSent} from ${CLIENT_ID}`
    });

    client.publish(TOPIC, payload, { qos: 0 }, (err) => {
      if (err) {
        console.error(JSON.stringify({
          timestamp: new Date().toISOString(),
          type: 'ERROR',
          error: err.message,
          message_number: messagesSent
        }));
      } else {
        console.log(JSON.stringify({
          timestamp: new Date().toISOString(),
          type: 'PUBLISH',
          message_number: messagesSent,
          topic: TOPIC
        }));
      }
    });
  }, PUBLISH_INTERVAL);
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
    total_published: messagesSent
  }));
});

// Handle termination signals
process.on('SIGINT', () => {
  clearInterval(intervalId);
  client.end();
  process.exit(0);
});

process.on('SIGTERM', () => {
  clearInterval(intervalId);
  client.end();
  process.exit(0);
});
