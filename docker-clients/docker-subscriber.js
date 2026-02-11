#!/usr/bin/env node

// Simple Docker MQTT Subscriber
// Connects to Azure Aedes broker and subscribes to messages

const mqtt = require('mqtt');

// Get configuration from environment variables
const BROKER_HOST = process.env.BROKER_HOST || 'localhost';
const BROKER_PORT = parseInt(process.env.BROKER_PORT || '1883');
const CLIENT_ID = process.env.CLIENT_ID || 'docker-subscriber';
const TOPICS = (process.env.TOPICS || 'test/+').split(',');
const MAX_MESSAGES = parseInt(process.env.MAX_MESSAGES || '0'); // 0 = unlimited

console.log('🐳 Docker MQTT Subscriber Starting');
console.log(`📡 Broker: ${BROKER_HOST}:${BROKER_PORT}`);
console.log(`🆔 Client ID: ${CLIENT_ID}`);
console.log(`📥 Topics: ${TOPICS.join(', ')}`);
console.log(`📊 Max messages: ${MAX_MESSAGES || 'unlimited'}`);
console.log('');

const client = mqtt.connect(`mqtt://${BROKER_HOST}:${BROKER_PORT}`, {
  clientId: CLIENT_ID
});

let messagesReceived = 0;
let startTime;

client.on('connect', () => {
  console.log('✅ Connected to MQTT broker');
  startTime = Date.now();
  
  // Subscribe to all topics
  TOPICS.forEach(topic => {
    client.subscribe(topic, (err) => {
      if (err) {
        console.error(`❌ Subscribe error for ${topic}:`, err);
      } else {
        console.log(`✅ Subscribed to: ${topic}`);
      }
    });
  });
});

client.on('message', (topic, message) => {
  messagesReceived++;
  
  try {
    const data = JSON.parse(message.toString());
    console.log(`📥 [${messagesReceived}] ${topic}: ${data.message || data} from ${data.clientId || 'unknown'}`);
  } catch (err) {
    // Not JSON, just show raw message
    console.log(`📥 [${messagesReceived}] ${topic}: ${message.toString()}`);
  }
  
  // Exit if reached max messages
  if (MAX_MESSAGES > 0 && messagesReceived >= MAX_MESSAGES) {
    const duration = (Date.now() - startTime) / 1000;
    console.log('');
    console.log(`✅ Received ${MAX_MESSAGES} messages in ${duration.toFixed(2)}s`);
    console.log(`📊 Rate: ${(messagesReceived / duration).toFixed(2)} messages/sec`);
    client.end();
  }
});

client.on('error', (err) => {
  console.error('❌ MQTT error:', err);
  process.exit(1);
});

client.on('close', () => {
  const duration = (Date.now() - startTime) / 1000;
  console.log('📪 Connection closed');
  console.log(`📊 Final: ${messagesReceived} messages in ${duration.toFixed(2)}s`);
});

// Handle graceful shutdown
process.on('SIGINT', () => {
  console.log('\n🛑 Graceful shutdown...');
  client.end();
});