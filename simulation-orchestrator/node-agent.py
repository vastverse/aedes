#!/usr/bin/env python3
"""
Node Agent - Runs on each simulation participant
Handles time sync, MQTT client execution, and result reporting
"""

import asyncio
import datetime
import json
import logging
import subprocess
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
from typing import Dict, Any
import paho.mqtt.client as mqtt
import sys
import os

class NodeAgent:
    def __init__(self):
        self.config = {}
        self.mqtt_clients = []
        self.results = {
            'messages_published': 0,
            'messages_received': 0,
            'errors': [],
            'start_time': None,
            'end_time': None,
            'status': 'initialized'
        }
        self.running = False
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('NodeAgent')
        
    def sync_time_ntp(self, ntp_server: str = "pool.ntp.org"):
        """Synchronize time using NTP"""
        try:
            # On Linux/Mac, use ntpdate or similar
            if sys.platform.startswith('linux'):
                subprocess.run(['sudo', 'ntpdate', ntp_server], check=True)
            elif sys.platform == 'darwin':  # macOS
                subprocess.run(['sudo', 'sntp', '-sS', ntp_server], check=True)
            
            self.logger.info(f"Time synchronized with NTP server {ntp_server}")
            return True
        except subprocess.CalledProcessError as e:
            self.logger.error(f"NTP sync failed: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Time sync error: {e}")
            return False
    
    def sync_time_coordinator(self, coordinator_time: str):
        """Synchronize time with coordinator-provided time"""
        try:
            # Parse coordinator time
            target_time = datetime.datetime.fromisoformat(coordinator_time)
            current_time = datetime.datetime.now(datetime.timezone.utc)
            
            drift = (target_time - current_time).total_seconds()
            
            if abs(drift) > 1.0:  # More than 1 second drift
                self.logger.warning(f"Clock drift detected: {drift:.2f} seconds")
                # In real implementation, you might adjust system clock
                # For simulation, we'll just log the drift
            
            self.logger.info(f"Time sync completed. Drift: {drift:.3f}s")
            return True
        except Exception as e:
            self.logger.error(f"Coordinator time sync failed: {e}")
            return False
    
    def create_publisher(self, client_id: str, broker_host: str, broker_port: int, config: Dict):
        """Create MQTT publisher client"""
        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                self.logger.info(f"Publisher {client_id} connected")
            else:
                self.logger.error(f"Publisher {client_id} connection failed: {rc}")
        
        def on_publish(client, userdata, mid):
            self.results['messages_published'] += 1
        
        def on_disconnect(client, userdata, rc):
            self.logger.info(f"Publisher {client_id} disconnected")
        
        client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION1, client_id=client_id)
        client.on_connect = on_connect
        client.on_publish = on_publish
        client.on_disconnect = on_disconnect
        
        try:
            client.connect(broker_host, broker_port, 60)
            client.loop_start()
            self.mqtt_clients.append(client)
            
            # Publisher logic
            def publish_messages():
                message_count = config.get('message_count', 100)
                interval_ms = config.get('interval_ms', 1000)
                topic = config.get('topic', 'test/topic')
                
                for i in range(message_count):
                    if not self.running:
                        break
                        
                    message = {
                        'client_id': client_id,
                        'message_id': i + 1,
                        'timestamp': datetime.datetime.now().isoformat(),
                        'payload': f"Message {i + 1} from {client_id}"
                    }
                    
                    result = client.publish(topic, json.dumps(message))
                    if result.rc != mqtt.MQTT_ERR_SUCCESS:
                        self.results['errors'].append(f"Publish failed for message {i + 1}")
                    
                    time.sleep(interval_ms / 1000.0)
                
                self.logger.info(f"Publisher {client_id} completed {message_count} messages")
            
            # Start publishing in separate thread
            publish_thread = threading.Thread(target=publish_messages)
            publish_thread.daemon = True
            publish_thread.start()
            
        except Exception as e:
            self.logger.error(f"Failed to create publisher {client_id}: {e}")
            self.results['errors'].append(f"Publisher creation failed: {e}")
    
    def create_subscriber(self, client_id: str, broker_host: str, broker_port: int, config: Dict):
        """Create MQTT subscriber client"""
        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                self.logger.info(f"Subscriber {client_id} connected")
                topics = config.get('topics', ['test/topic'])
                for topic in topics:
                    client.subscribe(topic)
                    self.logger.info(f"Subscribed to {topic}")
            else:
                self.logger.error(f"Subscriber {client_id} connection failed: {rc}")
        
        def on_message(client, userdata, msg):
            self.results['messages_received'] += 1
            # Optionally parse and log message details
            try:
                message_data = json.loads(msg.payload.decode())
                self.logger.debug(f"Received: {message_data.get('message_id', 'unknown')} from {message_data.get('client_id', 'unknown')}")
            except:
                pass
        
        def on_disconnect(client, userdata, rc):
            self.logger.info(f"Subscriber {client_id} disconnected")
        
        client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION1, client_id=client_id)
        client.on_connect = on_connect
        client.on_message = on_message
        client.on_disconnect = on_disconnect
        
        try:
            client.connect(broker_host, broker_port, 60)
            client.loop_start()
            self.mqtt_clients.append(client)
            
        except Exception as e:
            self.logger.error(f"Failed to create subscriber {client_id}: {e}")
            self.results['errors'].append(f"Subscriber creation failed: {e}")
    
    def start_mqtt_clients(self):
        """Start MQTT clients based on node role"""
        self.running = True
        self.results['start_time'] = datetime.datetime.now().isoformat()
        self.results['status'] = 'running'
        
        broker_host = self.config['broker']['host']
        broker_port = self.config['broker']['port']
        node_id = self.config['node_id']
        role = self.config['role']
        client_config = self.config['config']
        
        if role == 'publisher':
            self.create_publisher(f"{node_id}-pub", broker_host, broker_port, client_config)
            
        elif role == 'subscriber':
            self.create_subscriber(f"{node_id}-sub", broker_host, broker_port, client_config)
            
        elif role == 'mixed':
            # Create multiple publishers and subscribers
            pub_count = client_config.get('publishers', 1)
            sub_count = client_config.get('subscribers', 1)
            
            for i in range(pub_count):
                self.create_publisher(f"{node_id}-pub-{i}", broker_host, broker_port, client_config)
            
            for i in range(sub_count):
                self.create_subscriber(f"{node_id}-sub-{i}", broker_host, broker_port, client_config)
        
        self.logger.info(f"Started {len(self.mqtt_clients)} MQTT clients for role: {role}")
    
    def stop_mqtt_clients(self):
        """Stop all MQTT clients"""
        self.running = False
        self.results['end_time'] = datetime.datetime.now().isoformat()
        self.results['status'] = 'stopped'
        
        for client in self.mqtt_clients:
            try:
                client.loop_stop()
                client.disconnect()
            except Exception as e:
                self.logger.error(f"Error stopping client: {e}")
        
        self.mqtt_clients.clear()
        self.logger.info("All MQTT clients stopped")
    
    def get_status(self):
        """Get current node status"""
        return {
            'node_id': self.config.get('node_id', 'unknown'),
            'role': self.config.get('role', 'unknown'),
            'status': self.results['status'],
            'mqtt_clients': len(self.mqtt_clients),
            'messages_published': self.results['messages_published'],
            'messages_received': self.results['messages_received'],
            'errors': len(self.results['errors']),
            'uptime': time.time() - self.start_timestamp if hasattr(self, 'start_timestamp') else 0
        }
    
    def get_results(self):
        """Get final results"""
        return self.results.copy()

class AgentHTTPHandler(BaseHTTPRequestHandler):
    """HTTP handler for agent control endpoints"""
    
    def __init__(self, agent: NodeAgent, *args, **kwargs):
        self.agent = agent
        super().__init__(*args, **kwargs)
    
    def do_POST(self):
        """Handle POST requests"""
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            if self.path == '/config':
                # Receive configuration from orchestrator
                config = json.loads(post_data.decode())
                self.agent.config = config
                self.agent.logger.info(f"Configuration received for node {config.get('node_id', 'unknown')}")
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'config_received'}).encode())
                
            elif self.path == '/sync_time':
                # Handle time synchronization
                sync_data = json.loads(post_data.decode())
                method = sync_data.get('method', 'ntp')
                
                if method == 'ntp':
                    server = sync_data.get('server', 'pool.ntp.org')
                    success = self.agent.sync_time_ntp(server)
                else:
                    sync_time = sync_data.get('sync_time')
                    success = self.agent.sync_time_coordinator(sync_time)
                
                self.send_response(200 if success else 500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'synced' if success else 'failed'}).encode())
                
            elif self.path == '/start':
                # Start simulation
                self.agent.start_mqtt_clients()
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'started'}).encode())
                
            else:
                self.send_response(404)
                self.end_headers()
                
        except Exception as e:
            self.agent.logger.error(f"HTTP handler error: {e}")
            self.send_response(500)
            self.end_headers()
    
    def do_GET(self):
        """Handle GET requests"""
        try:
            if self.path == '/status':
                # Return current status
                status = self.agent.get_status()
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(status).encode())
                
            elif self.path == '/results':
                # Return final results
                results = self.agent.get_results()
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(results).encode())
                
            else:
                self.send_response(404)
                self.end_headers()
                
        except Exception as e:
            self.agent.logger.error(f"HTTP handler error: {e}")
            self.send_response(500)
            self.end_headers()
    
    def log_message(self, format, *args):
        """Suppress default HTTP logging"""
        pass

def create_handler(agent):
    """Create HTTP handler with agent instance"""
    def handler(*args, **kwargs):
        AgentHTTPHandler(agent, *args, **kwargs)
    return handler

if __name__ == "__main__":
    # Create agent instance
    agent = NodeAgent()
    agent.start_timestamp = time.time()
    
    # Start HTTP server for orchestrator communication
    server_port = int(os.environ.get('AGENT_PORT', '8080'))
    handler = create_handler(agent)
    
    httpd = HTTPServer(('0.0.0.0', server_port), handler)
    
    agent.logger.info(f"Node Agent starting on port {server_port}")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        agent.logger.info("Shutting down node agent")
        agent.stop_mqtt_clients()
        httpd.shutdown()