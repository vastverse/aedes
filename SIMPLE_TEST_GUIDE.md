# Simple Aedes Broker Test - Step by Step

This guide walks you through testing the basic Aedes broker locally to verify it's working correctly.

## 🎯 Goal
Test that:
1. Aedes broker starts and listens on port 1883
2. Publisher can connect and send 10 messages
3. Subscriber can connect and receive all 10 messages

## 📋 Step-by-Step Instructions

### Step 1: Start the Basic Aedes Broker
```bash
# From root directory
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

# Start the normal broker locally
node experiments/normal/broker.js
```

**Expected output:**
```json
{"timestamp":"2025-12-12T...","component":"BROKER","type":"INFO","message":"Aedes MQTT Broker starting","data":{"port":1883}}
{"timestamp":"2025-12-12T...","component":"BROKER","type":"INFO","message":"Broker listening","data":{"port":1883}}
```

Leave this terminal running. ✅

### Step 2: Test with Simple Publisher (New Terminal)
```bash
# Open new terminal
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

# Install MQTT client if not already installed
npm install mqtt

# Create simple test publisher
cat << 'EOF' > simple-test-publisher.js
#!/usr/bin/env node
const mqtt = require('mqtt');

const client = mqtt.connect('mqtt://localhost:1883', {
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
EOF

# Run the publisher
node simple-test-publisher.js
```

**Expected output:**
```
✅ Publisher connected to broker
📤 Published: Hello World 1
📤 Published: Hello World 2
📤 Published: Hello World 3
...
📤 Published: Hello World 10
✅ Published all 10 messages
```

### Step 3: Test with Simple Subscriber (New Terminal)
```bash
# Open another new terminal
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

# Create simple test subscriber
cat << 'EOF' > simple-test-subscriber.js
#!/usr/bin/env node
const mqtt = require('mqtt');

const client = mqtt.connect('mqtt://localhost:1883', {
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
EOF

# Run the subscriber
node simple-test-subscriber.js
```

**Expected output:**
```
✅ Subscriber connected to broker
✅ Subscribed to test/simple
📥 Received [1]: Hello World 1
📥 Received [2]: Hello World 2
📥 Received [3]: Hello World 3
...
📥 Received [10]: Hello World 10
✅ Received all 10 messages - SUCCESS!
```

## 🔍 What to Check in Broker Terminal

While publisher and subscriber are running, you should see in the broker terminal:

```json
{"timestamp":"...","component":"BROKER","type":"CONNECTION","data":{"client_id":"simple-test-publisher","event":"CONNECT","clients_connected":1}}
{"timestamp":"...","component":"BROKER","type":"CONNECTION","data":{"client_id":"simple-test-subscriber","event":"CONNECT","clients_connected":2}}
{"timestamp":"...","component":"BROKER","type":"SUBSCRIPTION","data":{"client_id":"simple-test-subscriber","topics":["test/simple"],"action":"SUBSCRIBE"}}
{"timestamp":"...","component":"BROKER","type":"PUBLISH","data":{"message_id":1,"topic":"test/simple","client_id":"simple-test-publisher"}}
{"timestamp":"...","component":"BROKER","type":"PUBLISH","data":{"message_id":2,"topic":"test/simple","client_id":"simple-test-publisher"}}
...
{"timestamp":"...","component":"BROKER","type":"CONNECTION","data":{"client_id":"simple-test-publisher","event":"DISCONNECT","clients_connected":1}}
{"timestamp":"...","component":"BROKER","type":"CONNECTION","data":{"client_id":"simple-test-subscriber","event":"DISCONNECT","clients_connected":0}}
```

## ✅ Success Criteria

- [ ] Broker starts without errors
- [ ] Publisher connects and sends 10 messages
- [ ] Subscriber connects and receives all 10 messages
- [ ] Broker logs show connections and message flow
- [ ] No error messages in any terminal

## 🚫 Troubleshooting

### Broker won't start?
```bash
# Check if port 1883 is already in use
lsof -i :1883

# If something is using it, kill it or use different port
```

### Publisher/Subscriber can't connect?
```bash
# Test basic connectivity
telnet localhost 1883

# Check broker is listening
netstat -an | grep 1883
```

### Messages not received?
- Make sure subscriber starts **before** publisher
- Check topic names match exactly (`test/simple`)
- Verify both clients connect to same broker (`localhost:1883`)

## 🎯 Next Steps

Once this basic test works:
1. ✅ Your Aedes broker is working correctly
2. ✅ MQTT pub/sub functionality is verified
3. ✅ Ready to test remote brokers on Azure VMs
4. ✅ Ready to test spatial MQTT with VAST.js

## 🧹 Cleanup

```bash
# Clean up test files
rm simple-test-publisher.js simple-test-subscriber.js

# Stop broker (Ctrl+C in broker terminal)
```

Your basic Aedes setup is now verified and ready! 🎉