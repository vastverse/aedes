#!/usr/bin/env python3
"""
MQTT Simulation Orchestrator
Coordinates distributed MQTT simulations across multiple nodes with precise timing
"""

import yaml
import asyncio
import datetime
import logging
from dataclasses import dataclass
from typing import List, Dict, Any
import subprocess
import json
import requests
from pathlib import Path

@dataclass
class NodeConfig:
    id: str
    ip: str
    role: str  # publisher, subscriber, broker, mixed
    config: Dict[str, Any]

@dataclass
class SimulationConfig:
    name: str
    start_time: datetime.datetime
    duration: str
    broker: Dict[str, Any]
    nodes: List[NodeConfig]
    time_sync: Dict[str, Any]

class SimulationOrchestrator:
    def __init__(self, config_file: str):
        self.config = self._load_config(config_file)
        self.nodes = []
        self.results = {}
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('SimulationOrchestrator')
        
    def _load_config(self, config_file: str) -> SimulationConfig:
        """Load simulation configuration from YAML file"""
        with open(config_file, 'r') as f:
            data = yaml.safe_load(f)
            
        # Parse start time
        start_time = datetime.datetime.fromisoformat(
            data['simulation']['start_time'].replace('Z', '+00:00')
        )
        
        # Parse nodes
        nodes = []
        for node_data in data['nodes']:
            nodes.append(NodeConfig(
                id=node_data['id'],
                ip=node_data['ip'],
                role=node_data['role'],
                config=node_data['config']
            ))
            
        return SimulationConfig(
            name=data['simulation']['name'],
            start_time=start_time,
            duration=data['simulation']['duration'],
            broker=data['broker'],
            nodes=nodes,
            time_sync=data['time_sync']
        )
    
    async def check_node_connectivity(self) -> bool:
        """Check if all nodes are reachable"""
        self.logger.info("Checking node connectivity...")
        
        tasks = []
        for node in self.config.nodes:
            tasks.append(self._ping_node(node))
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_reachable = True
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.logger.error(f"Node {self.config.nodes[i].id} unreachable: {result}")
                all_reachable = False
            else:
                self.logger.info(f"Node {self.config.nodes[i].id} is reachable")
                
        return all_reachable
    
    async def _ping_node(self, node: NodeConfig):
        """Check if a node is reachable"""
        try:
            # Try to ping the node
            result = subprocess.run(
                ['ping', '-c', '1', '-W', '2000', node.ip],
                capture_output=True,
                timeout=5
            )
            if result.returncode != 0:
                raise Exception(f"Ping failed")
            return True
        except Exception as e:
            raise Exception(f"Cannot reach {node.ip}: {e}")
    
    async def deploy_agents(self) -> bool:
        """Deploy node agents to all configured nodes"""
        self.logger.info("Deploying node agents...")
        
        tasks = []
        for node in self.config.nodes:
            tasks.append(self._deploy_agent_to_node(node))
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_deployed = True
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.logger.error(f"Failed to deploy to {self.config.nodes[i].id}: {result}")
                all_deployed = False
            else:
                self.logger.info(f"Agent deployed to {self.config.nodes[i].id}")
                
        return all_deployed
    
    async def _deploy_agent_to_node(self, node: NodeConfig):
        """Deploy agent to a specific node"""
        # This would copy node-agent.py and start it
        # Implementation depends on node type (Docker, SSH, etc.)
        try:
            if node.role in ['publisher', 'subscriber', 'mixed']:
                # Copy agent script to node
                await self._copy_file_to_node(node.ip, 'node-agent.py', '/tmp/node-agent.py')
                
                # Start agent with configuration
                config_data = {
                    'node_id': node.id,
                    'role': node.role,
                    'broker': self.config.broker,
                    'config': node.config,
                    'simulation': {
                        'name': self.config.name,
                        'start_time': self.config.start_time.isoformat(),
                        'duration': self.config.duration
                    }
                }
                
                # Send config to node
                await self._send_config_to_node(node.ip, config_data)
                
            return True
        except Exception as e:
            raise Exception(f"Deployment failed: {e}")
    
    async def _copy_file_to_node(self, ip: str, local_file: str, remote_file: str):
        """Copy file to remote node (placeholder - implement based on your setup)"""
        # This would use SCP, Docker copy, or other mechanism
        pass
    
    async def _send_config_to_node(self, ip: str, config: Dict):
        """Send configuration to node agent"""
        try:
            # Assuming node agent has HTTP endpoint
            response = requests.post(f"http://{ip}:8080/config", json=config, timeout=5)
            response.raise_for_status()
        except Exception as e:
            raise Exception(f"Failed to send config: {e}")
    
    async def synchronize_time(self) -> bool:
        """Ensure all nodes are time-synchronized"""
        self.logger.info("Synchronizing time across all nodes...")
        
        if self.config.time_sync['method'] == 'ntp':
            return await self._sync_ntp()
        else:
            return await self._sync_coordinator()
    
    async def _sync_ntp(self) -> bool:
        """Synchronize time using NTP"""
        tasks = []
        for node in self.config.nodes:
            tasks.append(self._sync_node_ntp(node))
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_synced = True
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.logger.error(f"NTP sync failed for {self.config.nodes[i].id}: {result}")
                all_synced = False
                
        return all_synced
    
    async def _sync_node_ntp(self, node: NodeConfig):
        """Sync individual node with NTP"""
        try:
            # Send NTP sync command to node
            response = requests.post(
                f"http://{node.ip}:8080/sync_time",
                json={'method': 'ntp', 'server': self.config.time_sync['server']},
                timeout=10
            )
            response.raise_for_status()
            return True
        except Exception as e:
            raise Exception(f"NTP sync failed: {e}")
    
    async def _sync_coordinator(self) -> bool:
        """Synchronize time using coordinator method"""
        # Send current time to all nodes for synchronization
        current_time = datetime.datetime.now(datetime.timezone.utc)
        
        tasks = []
        for node in self.config.nodes:
            tasks.append(self._send_time_to_node(node, current_time))
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return all(not isinstance(r, Exception) for r in results)
    
    async def _send_time_to_node(self, node: NodeConfig, sync_time: datetime.datetime):
        """Send synchronization time to node"""
        try:
            response = requests.post(
                f"http://{node.ip}:8080/sync_time",
                json={'method': 'coordinator', 'sync_time': sync_time.isoformat()},
                timeout=5
            )
            response.raise_for_status()
        except Exception as e:
            raise Exception(f"Time sync failed: {e}")
    
    async def wait_for_start_time(self):
        """Wait until the scheduled start time"""
        now = datetime.datetime.now(datetime.timezone.utc)
        wait_seconds = (self.config.start_time - now).total_seconds()
        
        if wait_seconds > 0:
            self.logger.info(f"Waiting {wait_seconds:.1f} seconds until start time {self.config.start_time}")
            
            # Show countdown for last 10 seconds
            while wait_seconds > 10:
                await asyncio.sleep(min(wait_seconds - 10, 60))  # Sleep in chunks
                now = datetime.datetime.now(datetime.timezone.utc)
                wait_seconds = (self.config.start_time - now).total_seconds()
                self.logger.info(f"T-minus {wait_seconds:.0f} seconds...")
            
            # Final countdown
            while wait_seconds > 0:
                self.logger.info(f"Starting in {wait_seconds:.1f} seconds...")
                await asyncio.sleep(1)
                now = datetime.datetime.now(datetime.timezone.utc)
                wait_seconds = (self.config.start_time - now).total_seconds()
        else:
            self.logger.warning("Start time is in the past! Starting immediately.")
    
    async def start_simulation(self):
        """Send start signal to all nodes"""
        self.logger.info("🚀 Starting simulation across all nodes!")
        
        tasks = []
        for node in self.config.nodes:
            tasks.append(self._start_node(node))
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        started_nodes = 0
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.logger.error(f"Failed to start {self.config.nodes[i].id}: {result}")
            else:
                started_nodes += 1
                
        self.logger.info(f"Started {started_nodes}/{len(self.config.nodes)} nodes")
    
    async def _start_node(self, node: NodeConfig):
        """Send start command to individual node"""
        try:
            response = requests.post(f"http://{node.ip}:8080/start", timeout=5)
            response.raise_for_status()
            return True
        except Exception as e:
            raise Exception(f"Start command failed: {e}")
    
    async def monitor_simulation(self):
        """Monitor simulation progress"""
        self.logger.info("Monitoring simulation progress...")
        
        # Parse duration (simple implementation - extend as needed)
        duration_minutes = int(self.config.duration.rstrip('m'))
        end_time = datetime.datetime.now() + datetime.timedelta(minutes=duration_minutes)
        
        while datetime.datetime.now() < end_time:
            # Collect status from all nodes
            await self._collect_status()
            await asyncio.sleep(30)  # Check every 30 seconds
            
        self.logger.info("Simulation time completed")
    
    async def _collect_status(self):
        """Collect status from all nodes"""
        tasks = []
        for node in self.config.nodes:
            tasks.append(self._get_node_status(node))
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, result in enumerate(results):
            if not isinstance(result, Exception):
                self.results[self.config.nodes[i].id] = result
    
    async def _get_node_status(self, node: NodeConfig):
        """Get status from individual node"""
        try:
            response = requests.get(f"http://{node.ip}:8080/status", timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception:
            return {'status': 'unreachable'}
    
    async def collect_results(self):
        """Collect final results from all nodes"""
        self.logger.info("Collecting final results...")
        
        tasks = []
        for node in self.config.nodes:
            tasks.append(self._collect_node_results(node))
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Save results
        timestamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
        results_file = f"simulation_results_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump(self.results, f, indent=2)
            
        self.logger.info(f"Results saved to {results_file}")
    
    async def _collect_node_results(self, node: NodeConfig):
        """Collect results from individual node"""
        try:
            response = requests.get(f"http://{node.ip}:8080/results", timeout=10)
            response.raise_for_status()
            self.results[node.id] = response.json()
        except Exception as e:
            self.logger.error(f"Failed to collect results from {node.id}: {e}")
    
    async def run_simulation(self):
        """Main simulation execution flow"""
        try:
            self.logger.info(f"🎯 Starting simulation: {self.config.name}")
            self.logger.info(f"📅 Scheduled start: {self.config.start_time}")
            self.logger.info(f"⏱️  Duration: {self.config.duration}")
            self.logger.info(f"🖥️  Nodes: {len(self.config.nodes)}")
            
            # Pre-flight checks
            if not await self.check_node_connectivity():
                self.logger.error("❌ Node connectivity check failed")
                return False
                
            if not await self.deploy_agents():
                self.logger.error("❌ Agent deployment failed")
                return False
                
            if not await self.synchronize_time():
                self.logger.error("❌ Time synchronization failed")
                return False
            
            # Wait for start time
            await self.wait_for_start_time()
            
            # Start simulation
            await self.start_simulation()
            
            # Monitor progress
            await self.monitor_simulation()
            
            # Collect results
            await self.collect_results()
            
            self.logger.info("✅ Simulation completed successfully!")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Simulation failed: {e}")
            return False

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python3 orchestrator.py <simulation.yaml>")
        sys.exit(1)
    
    config_file = sys.argv[1]
    if not Path(config_file).exists():
        print(f"Configuration file {config_file} not found")
        sys.exit(1)
    
    orchestrator = SimulationOrchestrator(config_file)
    success = asyncio.run(orchestrator.run_simulation())
    
    sys.exit(0 if success else 1)