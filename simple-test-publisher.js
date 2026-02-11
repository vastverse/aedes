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
  clientId: 'simple-test-publisher'
});

let messageCount = 0;

client.on('connect', () => {
  console.log('✅ Publisher connected to broker');
  
  const publishMessages = () => {
    if (messageCount >= 10) {
      console.log('✅ Published all 10 messages');
      client.end();
      return;
    }
    
    messageCount++;
    const message = `Hello World ${messageCount}`;
    
    client.publish('test/simple', message, (err) => {
      if (err) {
        console.error('❌ Publish error:', err);
      } else {
        console.log(`📤 Published: ${message}`);
      }
    });
    
    setTimeout(publishMessages, 1000); // Wait 1 second between messages
  };
  
  publishMessages();
});

client.on('error', (err) => {
  console.error('❌ Publisher error:', err);
});