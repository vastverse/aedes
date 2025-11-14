#!/usr/bin/env python3
"""
Generate dynamic docker-compose.yml with configurable publishers, subscribers, and messages
Usage: python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100 --interval 1000
"""

import argparse
import sys

def generate_broker_service():
    """Generate the broker service definition"""
    return """  broker:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: aedes-broker
    ports:
      - "1883:1883"
    volumes:
      - broker-data:/app/data
      - ./logs:/app/logs
    environment:
      - NODE_ENV=production
    networks:
      - mqtt-network
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "node", "-e", "require('net').createConnection(1883, '127.0.0.1', function(){process.exit(0)})"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 5s
    entrypoint: /bin/sh
    command:
      - -c
      - |
        node -e "
        var aedes = require('./aedes.js');
        var net = require('net');
        var Logger = require('./lib/logger.js');
        var logger = new Logger({component: 'BROKER'});
        var broker = aedes.createServer();
        var connectedClients = 0;
        var totalPublished = 0;

        logger.logInfo('Aedes MQTT Broker starting', {port: 1883});

        broker.on('clientConnect', function(client) {
          connectedClients++;
          logger.logConnection(client.id, 'CONNECT', connectedClients);
        });

        broker.on('clientDisconnect', function(client) {
          connectedClients--;
          logger.logConnection(client.id, 'DISCONNECT', connectedClients);
        });

        broker.on('publish', function(packet, client) {
          totalPublished++;
          var payload = packet.payload ? packet.payload.toString() : '';
          logger.logPublish(totalPublished, packet.topic, payload, client ? client.id : 'system');
        });

        broker.on('subscribe', function(subscriptions, client) {
          var topics = subscriptions.map(function(s) { return s.topic; });
          logger.logSubscription(client.id, topics, 'SUBSCRIBE');
        });

        net.createServer(broker.handle.bind(broker)).listen(1883, function() {
          logger.logInfo('Broker listening', {port: 1883});
        });

        setInterval(function() {
          var usedMem = (require('os').totalmem() - require('os').freemem()) / 1024 / 1024;
          var totalMem = require('os').totalmem() / 1024 / 1024;
          logger.logStats({
            connected_clients: connectedClients,
            total_published: totalPublished,
            memory_used_mb: Math.round(usedMem),
            memory_total_mb: Math.round(totalMem),
            uptime_seconds: Math.floor(process.uptime())
          });
        }, 10000);
        "
"""

def generate_publisher_service(pub_num, messages_per_pub, interval):
    """Generate a publisher service definition"""
    topic = f"test/pub{pub_num}/data"
    
    return f"""  publisher{pub_num}:
    build:
      context: .
      dockerfile: Dockerfile.pub
    container_name: mqtt-publisher-{pub_num}
    depends_on:
      broker:
        condition: service_healthy
    volumes:
      - ./logs:/app/logs
    networks:
      - mqtt-network
    restart: unless-stopped
    entrypoint: /bin/sh
    command:
      - -c
      - |
        node -e "
        var mqtt = require('mqtt');
        var os = require('os');
        var Logger = require('./lib/logger.js');
        var logger = new Logger({{component: 'PUB{pub_num}'}});

        var client = mqtt.connect('mqtt://broker:1883', {{
          clientId: 'publisher{pub_num}',
          reconnectPeriod: 3000
        }});

        var messageCount = 0;
        var targetMessages = {messages_per_pub};
        var publishInterval = {interval};
        var pubTopic = '{topic}';

        client.on('connect', function() {{
          logger.logInfo('Publisher {pub_num} connected', {{clientId: 'publisher{pub_num}'}});
          
          var publishTimer = setInterval(function() {{
            if (messageCount >= targetMessages) {{
              clearInterval(publishTimer);
              clearInterval(memoryTimer);
              logger.logInfo('Publisher {pub_num} completed', {{
                total_published: messageCount,
                target: targetMessages
              }});
              setTimeout(function() {{ process.exit(0); }}, 5000);
              return;
            }}
            
            messageCount++;
            var payload = JSON.stringify({{
              publisher: {pub_num},
              message_number: messageCount,
              timestamp: new Date().toISOString(),
              data: 'Sample data from publisher {pub_num}'
            }});
            
            client.publish(pubTopic, payload, function(err) {{
              if (!err) {{
                logger.logPublish(messageCount, pubTopic, payload, 'publisher{pub_num}');
              }}
            }});
          }}, publishInterval);
        }});

        client.on('error', function(err) {{
          logger.logError('Publisher {pub_num} error', err.message);
        }});

        var memoryTimer = setInterval(function() {{
          var freeMem = os.freemem() / 1024 / 1024;
          var totalMem = os.totalmem() / 1024 / 1024;
          var usedMem = totalMem - freeMem;
          logger.logMemory(freeMem, totalMem, (usedMem / totalMem * 100).toFixed(2));
        }}, 5000);
        "
"""

def generate_subscriber_service(sub_num, total_pubs):
    """Generate a subscriber service definition"""
    # Subscribe to all publisher topics
    topic_pattern = "test/+/data"
    
    return f"""  subscriber{sub_num}:
    build:
      context: .
      dockerfile: Dockerfile.sub
    container_name: mqtt-subscriber-{sub_num}
    depends_on:
      broker:
        condition: service_healthy
    volumes:
      - ./logs:/app/logs
    networks:
      - mqtt-network
    restart: unless-stopped
    entrypoint: /bin/sh
    command:
      - -c
      - |
        node -e "
        var mqtt = require('mqtt');
        var os = require('os');
        var Logger = require('./lib/logger.js');
        var logger = new Logger({{component: 'SUB{sub_num}'}});

        var client = mqtt.connect('mqtt://broker:1883', {{
          clientId: 'subscriber{sub_num}',
          reconnectPeriod: 3000
        }});

        var receivedCount = 0;

        client.on('connect', function() {{
          logger.logInfo('Subscriber {sub_num} connected', {{clientId: 'subscriber{sub_num}'}});
          client.subscribe('{topic_pattern}', function(err) {{
            if (!err) {{
              logger.logSubscription('subscriber{sub_num}', ['{topic_pattern}'], 'SUBSCRIBE');
            }}
          }});
        }});

        client.on('message', function(topic, message) {{
          receivedCount++;
          try {{
            var payload = message.toString();
            logger.logReceive(receivedCount, topic, payload);
          }} catch(e) {{
            logger.logError('Subscriber {sub_num} parse error', e.message);
          }}
        }});

        client.on('error', function(err) {{
          logger.logError('Subscriber {sub_num} error', err.message);
        }});

        var memoryTimer = setInterval(function() {{
          var freeMem = os.freemem() / 1024 / 1024;
          var totalMem = os.totalmem() / 1024 / 1024;
          var usedMem = totalMem - freeMem;
          logger.logMemory(freeMem, totalMem, (usedMem / totalMem * 100).toFixed(2));
        }}, 5000);
        "
"""

def generate_compose_file(publishers, subscribers, messages, interval):
    """Generate complete docker-compose.yml file"""
    
    compose = """version: '3.8'

services:
"""
    
    # Add broker
    compose += generate_broker_service()
    
    # Add publishers
    for i in range(1, publishers + 1):
        compose += "\n" + generate_publisher_service(i, messages, interval)
    
    # Add subscribers
    for i in range(1, subscribers + 1):
        compose += "\n" + generate_subscriber_service(i, publishers)
    
    # Add networks and volumes
    compose += """
networks:
  mqtt-network:
    driver: bridge

volumes:
  broker-data:
    driver: local
"""
    
    return compose

def main():
    parser = argparse.ArgumentParser(
        description='Generate dynamic docker-compose.yml for MQTT testing',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100
  python3 generate_compose.py -p 5 -s 100 -m 1000 -i 2000
  python3 generate_compose.py --publishers 1 --subscribers 10 --messages 500 --interval 500
        """
    )
    
    parser.add_argument('-p', '--publishers', type=int, default=2, 
                       help='Number of publishers (default: 2)')
    parser.add_argument('-s', '--subscribers', type=int, default=50,
                       help='Number of subscribers (default: 50)')
    parser.add_argument('-m', '--messages', type=int, default=100,
                       help='Messages per publisher (default: 100)')
    parser.add_argument('-i', '--interval', type=int, default=1000,
                       help='Interval between messages in ms (default: 1000)')
    parser.add_argument('-o', '--output', default='docker-compose.yml',
                       help='Output file (default: docker-compose.yml)')
    
    args = parser.parse_args()
    
    # Validate inputs
    if args.publishers < 1:
        print("Error: --publishers must be >= 1", file=sys.stderr)
        sys.exit(1)
    if args.subscribers < 1:
        print("Error: --subscribers must be >= 1", file=sys.stderr)
        sys.exit(1)
    if args.messages < 1:
        print("Error: --messages must be >= 1", file=sys.stderr)
        sys.exit(1)
    if args.interval < 100:
        print("Error: --interval must be >= 100ms", file=sys.stderr)
        sys.exit(1)
    
    # Generate compose file
    compose_content = generate_compose_file(
        args.publishers,
        args.subscribers,
        args.messages,
        args.interval
    )
    
    # Write to file
    try:
        with open(args.output, 'w') as f:
            f.write(compose_content)
        
        print(f"✓ Generated docker-compose.yml")
        print(f"  • Publishers:     {args.publishers}")
        print(f"  • Subscribers:    {args.subscribers}")
        print(f"  • Messages/pub:   {args.messages}")
        print(f"  • Interval:       {args.interval}ms")
        print(f"  • Total messages: {args.publishers * args.messages}")
        print(f"  • Output file:    {args.output}")
        print()
        print(f"Next steps:")
        print(f"  1. docker-compose up")
        print(f"  2. Wait for {args.publishers} publishers to finish")
        print(f"  3. python3 analyze_logs.py logs/pub1.jsonl")
        
    except Exception as e:
        print(f"Error writing file: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
