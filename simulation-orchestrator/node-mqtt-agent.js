#!/usr/bin/env node
/**
 * Node.js MQTT Agent - Runs MQTT clients for distributed simulation
 * Uses same Node.js mqtt library as your working test scripts
 */

const mqtt = require('mqtt');
const http = require('http');
const fs = require('fs');
const path = require('path');

class NodeMQTTAgent {
    constructor(port = 8080) {
        this.port = port;
        this.config = {};
        this.mqttClients = [];
        this.results = {
            messages_published: 0,
            messages_received: 0,
            errors: [],
            start_time: null,
            end_time: null,
            status: 'initialized'
        };
        this.running = false;
        
        // Load broker from .env
        this.brokerHost = this.loadBrokerHost();
        
        console.log(`🤖 Node Agent starting on port ${port}`);
        console.log(`🌐 Will connect to broker: ${this.brokerHost}`);
        
        this.startHttpServer();
    }
    
    loadBrokerHost() {
        try {
            const envPath = path.join(__dirname, '..', 'remote-testing', '.env');
            const envContent = fs.readFileSync(envPath, 'utf8');
            const match = envContent.match(/MQTT_BROKER_HOST=(.+)/);
            if (match) {
                return match[1].trim();
            }
        } catch (err) {
            console.log(`⚠️  Could not load .env file: ${err.message}`);
        }
        return 'localhost'; // Fallback
    }
    
    startHttpServer() {
        const server = http.createServer((req, res) => {
            this.handleHttpRequest(req, res);
        });
        
        server.listen(this.port, () => {
            console.log(`✅ Node Agent HTTP server running on port ${this.port}`);
        });
    }
    
    handleHttpRequest(req, res) {
        const url = req.url;
        const method = req.method;
        
        // Set CORS headers
        res.setHeader('Access-Control-Allow-Origin', '*');
        res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE');
        res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
        
        if (method === 'OPTIONS') {
            res.writeHead(200);
            res.end();
            return;
        }
        
        let body = '';
        req.on('data', chunk => {
            body += chunk.toString();
        });
        
        req.on('end', () => {
            try {
                this.routeRequest(url, method, body, res);
            } catch (error) {
                console.error('HTTP handler error:', error);
                res.writeHead(500);
                res.end(JSON.stringify({ error: error.message }));
            }
        });
    }
    
    routeRequest(url, method, body, res) {
        if (url === '/health' && method === 'GET') {
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ status: 'healthy', timestamp: new Date().toISOString() }));
            
        } else if (url === '/config' && method === 'POST') {
            this.config = JSON.parse(body);
            console.log(`📝 Configuration received for node ${this.config.id || 'unknown'}`);
            res.writeHead(200);
            res.end(JSON.stringify({ status: 'configured' }));
            
        } else if (url === '/sync' && method === 'POST') {
            const syncData = JSON.parse(body);
            const drift = (Date.now() - syncData.timestamp) / 1000;
            console.log(`🕐 Time sync completed. Drift: ${drift.toFixed(3)}s`);
            res.writeHead(200);
            res.end(JSON.stringify({ 
                status: 'synced', 
                local_time: Date.now(),
                drift: drift
            }));
            
        } else if (url === '/start' && method === 'POST') {
            this.startMQTTClients();
            res.writeHead(200);
            res.end(JSON.stringify({ status: 'started' }));
            
        } else if (url === '/stop' && method === 'POST') {
            this.stopMQTTClients();
            res.writeHead(200);
            res.end(JSON.stringify({ status: 'stopped' }));
            
        } else if (url === '/results' && method === 'GET') {
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify(this.results));
            
        } else {
            res.writeHead(404);
            res.end(JSON.stringify({ error: 'Not found' }));
        }
    }
    
    startMQTTClients() {
        this.running = true;
        this.results.start_time = new Date().toISOString();
        this.results.status = 'running';
        
        console.log(`🚀 Starting MQTT clients for role: ${this.config.role}`);
        
        const role = this.config.role;
        const nodeConfig = this.config.config || {};
        
        if (role === 'publisher' || role === 'mixed') {
            this.startPublishers(nodeConfig);
        }
        
        if (role === 'subscriber' || role === 'mixed') {
            this.startSubscribers(nodeConfig);
        }
    }
    
    startPublishers(config) {
        const pubCount = config.publishers || 1;
        
        for (let i = 0; i < pubCount; i++) {
            const clientId = `${this.config.id}-pub-${i}`;
            const client = mqtt.connect(`mqtt://${this.brokerHost}:1883`, {
                clientId: clientId
            });
            
            client.on('connect', () => {
                console.log(`✅ Publisher ${clientId} connected`);
                this.publishMessages(client, config);
            });
            
            client.on('error', (err) => {
                console.error(`❌ Publisher ${clientId} error:`, err);
                this.results.errors.push(`Publisher error: ${err.message}`);
            });
            
            this.mqttClients.push(client);
        }
    }
    
    publishMessages(client, config) {
        const messageCount = config.message_count || 100;
        const intervalMs = config.interval_ms || 1000;
        const topics = config.topics || ['test/topic'];
        
        let published = 0;
        
        const publish = () => {
            if (!this.running || published >= messageCount) {
                console.log(`✅ Publisher ${client.options.clientId} completed`);
                return;
            }
            
            const topic = topics[published % topics.length];
            const message = JSON.stringify({
                message_id: published + 1,
                client_id: client.options.clientId,
                timestamp: Date.now(),
                data: `Message ${published + 1} from ${client.options.clientId}`
            });
            
            client.publish(topic, message, (err) => {
                if (err) {
                    console.error(`❌ Publish error:`, err);
                    this.results.errors.push(`Publish error: ${err.message}`);
                } else {
                    this.results.messages_published++;
                    console.log(`📤 Published [${this.results.messages_published}]: ${topic}`);
                }
            });
            
            published++;
            setTimeout(publish, intervalMs);
        };
        
        setTimeout(publish, 1000); // Start after 1 second
    }
    
    startSubscribers(config) {
        const subCount = config.subscribers || 1;
        
        for (let i = 0; i < subCount; i++) {
            const clientId = `${this.config.id}-sub-${i}`;
            const client = mqtt.connect(`mqtt://${this.brokerHost}:1883`, {
                clientId: clientId
            });
            
            client.on('connect', () => {
                console.log(`✅ Subscriber ${clientId} connected`);
                
                const topics = config.topics || ['test/+'];
                topics.forEach(topic => {
                    client.subscribe(topic, (err) => {
                        if (err) {
                            console.error(`❌ Subscribe error for ${topic}:`, err);
                        } else {
                            console.log(`✅ Subscribed to ${topic}`);
                        }
                    });
                });
            });
            
            client.on('message', (topic, message) => {
                this.results.messages_received++;
                console.log(`📥 Received [${this.results.messages_received}]: ${topic}`);
                
                try {
                    const data = JSON.parse(message.toString());
                    console.log(`   From: ${data.client_id}, ID: ${data.message_id}`);
                } catch (err) {
                    console.log(`   Raw: ${message.toString().substring(0, 50)}...`);
                }
            });
            
            client.on('error', (err) => {
                console.error(`❌ Subscriber ${clientId} error:`, err);
                this.results.errors.push(`Subscriber error: ${err.message}`);
            });
            
            this.mqttClients.push(client);
        }
    }
    
    stopMQTTClients() {
        this.running = false;
        this.results.end_time = new Date().toISOString();
        this.results.status = 'stopped';
        
        console.log(`🛑 Stopping ${this.mqttClients.length} MQTT clients`);
        
        this.mqttClients.forEach(client => {
            client.end();
        });
        
        this.mqttClients = [];
        console.log(`✅ All MQTT clients stopped`);
    }
}

// Start the agent
const port = process.env.AGENT_PORT || 8080;
new NodeMQTTAgent(port);