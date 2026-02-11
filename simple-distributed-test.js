#!/usr/bin/env node

// Simple Node.js Distributed MQTT Test
// Based on your working simple-test scripts

const mqtt = require('mqtt');
const fs = require('fs');
const path = require('path');

// Load Azure broker IP from .env file
let brokerHost = 'localhost';
try {
  const envPath = path.join(__dirname, '../remote-testing', '.env');
  const envContent = fs.readFileSync(envPath, 'utf8');
  const match = envContent.match(/MQTT_BROKER_HOST=(.+)/);
  if (match) {
    brokerHost = match[1].trim();
    console.log(`🌐 Using Azure broker: ${brokerHost}`);
  }
} catch (err) {
  console.log(`⚠️  Using localhost: ${err.message}`);
}

// Configuration
const NUM_PUBLISHERS = 3;
const NUM_SUBSCRIBERS = 2;
const MESSAGES_PER_PUB = 20;
const INTERVAL_MS = 500;

console.log('🚀 Starting Simple Distributed MQTT Test');
console.log(`📡 Broker: ${brokerHost}:1883`);
console.log(`📤 Publishers: ${NUM_PUBLISHERS} (${MESSAGES_PER_PUB} msgs each)`);
console.log(`📥 Subscribers: ${NUM_SUBSCRIBERS}`);
console.log('');

let totalReceived = 0;
let totalExpected = NUM_PUBLISHERS * MESSAGES_PER_PUB;

// Start Subscribers
for (let i = 1; i <= NUM_SUBSCRIBERS; i++) {
  const subClient = mqtt.connect(`mqtt://${brokerHost}:1883`, {
    clientId: `subscriber-${i}`
  });
  
  subClient.on('connect', () => {
    console.log(`✅ Subscriber-${i} connected`);
    subClient.subscribe('test/distributed/+', (err) => {
      if (!err) {
        console.log(`✅ Subscriber-${i} subscribed to test/distributed/+`);
      }
    });
  });
  
  subClient.on('message', (topic, message) => {
    totalReceived++;
    const data = JSON.parse(message.toString());
    console.log(`📥 Sub-${i} received: ${data.message} from ${data.publisher} [${totalReceived}/${totalExpected}]`);
    
    if (totalReceived >= totalExpected) {
      console.log('');
      console.log('🎉 ALL MESSAGES RECEIVED!');
      console.log(`✅ Test completed successfully: ${totalReceived}/${totalExpected} messages`);
      process.exit(0);
    }
  });
  
  subClient.on('error', (err) => {
    console.error(`❌ Subscriber-${i} error:`, err);
  });
}

// Start Publishers after short delay
setTimeout(() => {
  for (let i = 1; i <= NUM_PUBLISHERS; i++) {
    const pubClient = mqtt.connect(`mqtt://${brokerHost}:1883`, {
      clientId: `publisher-${i}`
    });
    
    pubClient.on('connect', () => {
      console.log(`✅ Publisher-${i} connected`);
      
      let messageCount = 0;
      const publishMessages = () => {
        if (messageCount >= MESSAGES_PER_PUB) {
          console.log(`✅ Publisher-${i} finished (${MESSAGES_PER_PUB} messages)`);
          pubClient.end();
          return;
        }
        
        messageCount++;
        const message = {
          publisher: `publisher-${i}`,
          message: `Hello from pub-${i} #${messageCount}`,
          timestamp: new Date().toISOString(),
          messageId: `${i}-${messageCount}`
        };
        
        pubClient.publish(`test/distributed/pub${i}`, JSON.stringify(message), (err) => {
          if (err) {
            console.error(`❌ Pub-${i} error:`, err);
          } else {
            console.log(`📤 Pub-${i} sent: ${message.message}`);
          }
        });
        
        setTimeout(publishMessages, INTERVAL_MS);
      };
      
      // Start publishing after small random delay to avoid collision
      setTimeout(publishMessages, Math.random() * 1000);
    });
    
    pubClient.on('error', (err) => {
      console.error(`❌ Publisher-${i} error:`, err);
    });
  }
}, 2000); // Wait 2 seconds for subscribers to connect

// Timeout after 60 seconds
setTimeout(() => {
  console.log('');
  console.log('⏰ Test timeout reached');
  console.log(`📊 Final results: ${totalReceived}/${totalExpected} messages received`);
  process.exit(totalReceived >= totalExpected ? 0 : 1);
}, 60000);