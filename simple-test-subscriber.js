#!/usr/bin/env node
const mqtt = require('mqtt');
const fs = require('fs');
const path = require('path');

// Load Azure broker IP from .env file
let brokerHost = 'localhost'; // Default fallback
try {
  const envPath = path.join(__dirname, 'remote-testing', '.env');
  const envContent = fs.readFileSync(envPath, 'utf8');
  const match = envContent.match(/MQTT_BROKER_HOST=(.+)/);
  if (match) {
    brokerHost = match[1].trim();
    console.log(`🌐 Using Azure broker: ${brokerHost}`);
  } else {
    console.log(`⚠️  No MQTT_BROKER_HOST found in .env, using localhost`);
  }
} catch (err) {
  console.log(`⚠️  Could not load .env file, using localhost: ${err.message}`);
}

const client = mqtt.connect(`mqtt://${brokerHost}:1883`, {
  clientId: 'simple-test-subscriber'
});

let messagesReceived = 0;

client.on('connect', () => {
  console.log('✅ Subscriber connected to broker');
  
  client.subscribe('test/simple', (err) => {
    if (err) {
      console.error('❌ Subscribe error:', err);
    } else {
      console.log('✅ Subscribed to test/simple');
    }
  });
});

client.on('message', (topic, message) => {
  messagesReceived++;
  console.log(`📥 Received [${messagesReceived}]: ${message.toString()}`);
  
  if (messagesReceived >= 10) {
    console.log('✅ Received all 10 messages - SUCCESS!');
    client.end();
  }
});

client.on('error', (err) => {
  console.error('❌ Subscriber error:', err);
});