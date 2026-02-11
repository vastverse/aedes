#!/usr/bin/env node

// Simple Docker MQTT Publisher
// Connects to Azure Aedes broker and publishes messages

const mqtt = require('mqtt');

// Get configuration from environment variables
const BROKER_HOST = process.env.BROKER_HOST || 'localhost';
const BROKER_PORT = parseInt(process.env.BROKER_PORT || '1883');
const CLIENT_ID = process.env.CLIENT_ID || 'docker-publisher';
const TOPIC = process.env.TOPIC || 'test/docker';
const MESSAGE_COUNT = parseInt(process.env.MESSAGE_COUNT || '10');
const INTERVAL_MS = parseInt(process.env.INTERVAL_MS || '1000');

console.log('🐳 Docker MQTT Publisher Starting');
console.log(`📡 Broker: ${BROKER_HOST}:${BROKER_PORT}`);
console.log(`🆔 Client ID: ${CLIENT_ID}`);
console.log(`📤 Topic: ${TOPIC}`);
console.log(`📊 Messages: ${MESSAGE_COUNT} (every ${INTERVAL_MS}ms)`);
console.log('');

const client = mqtt.connect(`mqtt://${BROKER_HOST}:${BROKER_PORT}`, {
  clientId: CLIENT_ID
});

let messageCount = 0;
let startTime;

client.on('connect', () => {
  console.log('✅ Connected to MQTT broker');
  startTime = Date.now();
  
  const publishMessages = () => {
    if (messageCount >= MESSAGE_COUNT) {
      const duration = (Date.now() - startTime) / 1000;
      console.log('');
      console.log(`✅ Published all ${MESSAGE_COUNT} messages in ${duration.toFixed(2)}s`);
      console.log(`📊 Rate: ${(MESSAGE_COUNT / duration).toFixed(2)} messages/sec`);
      client.end();
      return;
    }
    
    messageCount++;
    const message = {
      clientId: CLIENT_ID,
      messageId: messageCount,
      message: `Hello from ${CLIENT_ID} #${messageCount}`,
      timestamp: new Date().toISOString(),
      topic: TOPIC
    };
    
    client.publish(TOPIC, JSON.stringify(message), (err) => {
      if (err) {
        console.error(`❌ Publish error: ${err}`);
      } else {
        console.log(`📤 [${messageCount}/${MESSAGE_COUNT}] Published: ${message.message}`);
      }
    });
    
    setTimeout(publishMessages, INTERVAL_MS);
  };
  
  publishMessages();
});

client.on('error', (err) => {
  console.error('❌ MQTT error:', err);
  process.exit(1);
});

client.on('close', () => {
  console.log('📪 Connection closed');
});