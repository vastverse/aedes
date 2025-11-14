
const aedesOpts = {
  VAST: true,
  VASTGateway: true,
  VASTx: 250,
  VASTy: 500,
  VASTport: 8000,
  VASTradius: 50
};

const fs = require('fs');
const path = require('path');
// const aedes = require('../aedes');
const aedes = require('../../aedes');
const net = require('net');
const mqtt = require('mqtt');


function startBroker(port = 1883) {
    // const broker = aedes(aedesOpts);
    const broker = aedes({
    ...aedesOpts,
    authenticate: (client, username, password, cb) => cb(null, true) // accept everyone
  });

    // Attach the matcher manually if needed
    if (!broker.matcher && typeof broker.createMatcher === 'function') {
        broker.matcher = broker.createMatcher();
    }

    broker.on('subscribe', (subscriptions, client) => {
        subscriptions.forEach(sub => {
            logToFile(`Client ${client ? client.id : 'unknown'} subscribed to ${sub.topic}`);
        });
    });

    broker.on('publish', (packet, client) => {
        if (!packet.topic.startsWith('$SYS')) {
            logToFile(`${client ? client.id : 'BROKER'} published to ${packet.topic}: ${packet.payload.toString()}`);
        }
    });

    const server = net.createServer(broker.handle);

    server.listen(port, () => {
        logToFile(`Aedes broker started on port ${port}`);
    });

    return { broker, server };
}


// Ensure logs directory exists
const LOGS_DIR = path.join(__dirname, 'logs');
const CENTRAL_CLIENT_LOG_PATH = path.join(LOGS_DIR, 'client_events.log');
fs.mkdirSync(LOGS_DIR, { recursive: true });

const SCRIPT_FILE = 'simulationScript.txt';

// Centralized logging functions
function logToFile(message) {
    const timestamp = Date.now();
    const line = `[${timestamp}] ${message}\n`;
    console.log(line.trim());
    
    const logPath = path.join(LOGS_DIR, 'broker.log');
    fs.appendFile(logPath, line, (err) => {
        if (err) console.error('Error writing to broker log:', err);
    });
}

function logClientEvent(clientId, message) {
    const logEntry = JSON.stringify({
        time: Date.now(),
        clientId: clientId,
        msg: message
    }) + '\n';

    fs.appendFile(CENTRAL_CLIENT_LOG_PATH, logEntry, (err) => {
        if (err) {
            console.error('Error writing to central client log:', err);
        }
    });
}

// Store clients for later use
const simulatedClients = {};

// function startBroker(port = 1883) {
//     const broker = aedes();

//     broker.on('subscribe', (subscriptions, client) => {
//         subscriptions.forEach(sub => {
//             logToFile(`Client ${client ? client.id : 'unknown'} subscribed to ${sub.topic}`);
//         });
//     });

//     broker.on('publish', (packet, client) => {
//         if (!packet.topic.startsWith('$SYS')) {
//             logToFile(`${client ? client.id : 'BROKER'} published to ${packet.topic}: ${packet.payload.toString()}`);
//         }
//     });

//     const server = net.createServer(broker.handle);

//     server.listen(port, () => {
//         logToFile(`Aedes broker started on port ${port}`);
//     });

//     return { broker, server };
// }

function createClient(clientId, host, port, x, y, r) {
    const url = `mqtt://${host}:${port}`;

    // The matcher’s mqttAuthenticate() does:  JSON.parse(password)
    // so we must pass a JSON string in the password field.
    const authPayload = JSON.stringify({ x, y, r });

    const options = {
        clientId,                 // same as before
        username : clientId,      // optional but handy for logs
        password : authPayload,   // <─ the important part
        clean    : true,
        reconnectPeriod : 1000,   // auto-reconnect every 1 s (optional)
        connectTimeout  : 30_000  // fail if no CONNACK in 30 s (optional)
    };

    const client = mqtt.connect(url, options);

    logClientEvent(clientId, 'Initializing client');

    client.on('connect', () => {
        logClientEvent(
            clientId,
            `Connected to ${url} (x=${x}, y=${y}, r=${r})`
        );
        simulatedClients[clientId] = { client, x, y, r };
    });

    client.on('reconnect', () => {
        logClientEvent(clientId, 'Reconnecting …');
    });

    client.on('error', (err) => {
        logClientEvent(clientId, `Connection error: ${err.message}`);
    });

    client.on('close', () => {
        logClientEvent(clientId, 'Disconnected');
    });

    client.on('message', (topic, message) => {
        logClientEvent(clientId, `Received message on ${topic}: ${message.toString()}`);
    });

    return client;
}

async function processScript(scriptPath) {
    try {
        const data = fs.readFileSync(scriptPath, 'utf-8');
        const lines = data.trim().split('\n');

        for (let index = 0; index < lines.length; index++) {
            const line = lines[index].trim();
            if (line === '' || line.startsWith('#')) continue;
            await processLine(line, index + 1);
        }
    } catch (err) {
        logToFile(`Error reading script: ${err.message}`);
    }
}

async function processLine(line, lineNumber) {
    const parts = line.trim().split(/\s+/);
    const command = parts[0];

    switch (command) {
        case 'newMatcher':
            const label = parts[1];
            const host = parts[3];
            const pubPort = 1883;
            logToFile(`Starting broker (${label}) at ${host}:${pubPort}`);
            startBroker(pubPort);
            break;

        case 'newClient':
            const clientId = parts[1];
            const clientHost = parts[2];
            const clientPort = 1883;
            const x = parseFloat(parts[3]);
            const y = parseFloat(parts[4]);
            const r = parseFloat(parts[5]);
            logToFile(`Creating client ${clientId} connecting to ${clientHost}:${clientPort}`);
            createClient(clientId, clientHost, clientPort, x, y, r);
            break;

        case 'subscribe':
            {
                const clientId = parts[1];
                const x = parseFloat(parts[2]);
                const y = parseFloat(parts[3]);
                const r = parseFloat(parts[4]);
                const channel = parseInt(parts[5]) || 1;

                const topic = `sp: <${JSON.stringify({ x, y, radius: r, channel })}>`;

                if (simulatedClients[clientId]) {
                    const { client } = simulatedClients[clientId];
                    client.subscribe(topic, (err) => {
                        if (err) {
                            logClientEvent(clientId, `Failed to subscribe to ${topic}: ${err.message}`);
                        } else {
                            logClientEvent(clientId, `Subscribed to ${topic}`);
                        }
                    });
                } else {
                    logToFile(`Client ${clientId} not found for subscribe`);
                }
            }
            break;

        case 'publish':
            {
                const clientId = parts[1];
                const x = parseFloat(parts[2]);
                const y = parseFloat(parts[3]);
                const r = parseFloat(parts[4]);
                const channel = parseInt(parts[5]) || 1;
                const message = parts.slice(6).join(' ').replace(/^"|"$/g, '');

                const topic = `sp: <${JSON.stringify({ x, y, radius: r, channel })}>`;

                if (simulatedClients[clientId]) {
                    const { client } = simulatedClients[clientId];
                    client.publish(topic, message, (err) => {
                        if (err) {
                            logClientEvent(clientId, `Failed to publish to ${topic}: ${err.message}`);
                        } else {
                            logClientEvent(clientId, `Published to ${topic}: ${message}`);
                        }
                    });
                } else {
                    logToFile(`Client ${clientId} not found for publish`);
                }
            }
            break;

        case 'wait':
            const waitTime = parseInt(parts[1]);
            logToFile(`Waiting for ${waitTime} ms`);
            await new Promise(resolve => setTimeout(resolve, waitTime));
            break;

        case 'end':
            logToFile("Simulation ended.");
            process.exit(0);
            break;

        default:
            logToFile(`Unknown command at line ${lineNumber}: ${command}`);
    }
}

// Start processing the simulation script
processScript(SCRIPT_FILE);
