#!/usr/bin/env python3

"""
Compare performance between Normal MQTT and Spatial MQTT broker logs
Generates side-by-side comparison report
"""

import json
import sys
from collections import defaultdict
from datetime import datetime

def analyze_log_file(filepath):
    """Analyze a single log file and extract key metrics"""
    
    stats = {
        'total_lines': 0,
        'unique_clients': set(),
        'test_clients': set(),
        'publishes': 0,
        'receives': 0,
        'connections': 0,
        'disconnections': 0,
        'messages_per_client': defaultdict(int),
        'receives_per_client': defaultdict(int),
        'first_publish': None,
        'last_publish': None,
        'first_receive': None,
        'last_receive': None,
        'errors': 0
    }
    
    print(f"\n📊 Analyzing: {filepath}")
    
    with open(filepath, 'r') as f:
        for line in f:
            stats['total_lines'] += 1
            
            try:
                entry = json.loads(line.strip())
                
                # Extract client ID
                client_id = entry.get('client_id') or entry.get('data', {}).get('client_id')
                if client_id:
                    stats['unique_clients'].add(client_id)
                    if 'test-' in client_id or 'spatial-test-' in client_id:
                        stats['test_clients'].add(client_id)
                
                # Count event types
                event_type = entry.get('type')
                
                if event_type == 'PUBLISH':
                    stats['publishes'] += 1
                    if client_id:
                        stats['messages_per_client'][client_id] += 1
                    
                    timestamp = entry.get('timestamp')
                    if timestamp:
                        if not stats['first_publish']:
                            stats['first_publish'] = timestamp
                        stats['last_publish'] = timestamp
                
                elif event_type == 'RECEIVE':
                    stats['receives'] += 1
                    if client_id:
                        stats['receives_per_client'][client_id] += 1
                    
                    timestamp = entry.get('timestamp')
                    if timestamp:
                        if not stats['first_receive']:
                            stats['first_receive'] = timestamp
                        stats['last_receive'] = timestamp
                
                elif event_type == 'CONNECT':
                    stats['connections'] += 1
                
                elif event_type == 'DISCONNECT':
                    stats['disconnections'] += 1
                
                elif event_type == 'ERROR':
                    stats['errors'] += 1
                    
            except json.JSONDecodeError:
                continue
    
    return stats

def calculate_duration(start_iso, end_iso):
    """Calculate duration between two ISO timestamps"""
    if not start_iso or not end_iso:
        return None
    
    try:
        start = datetime.fromisoformat(start_iso.replace('Z', '+00:00'))
        end = datetime.fromisoformat(end_iso.replace('Z', '+00:00'))
        return (end - start).total_seconds()
    except:
        return None

def print_comparison(normal_stats, spatial_stats):
    """Print side-by-side comparison"""
    
    print("\n" + "="*80)
    print("PERFORMANCE COMPARISON: Normal MQTT vs Spatial MQTT")
    print("="*80)
    
    print(f"\n{'Metric':<40} {'Normal MQTT':<20} {'Spatial MQTT':<20}")
    print("-"*80)
    
    # Log lines
    print(f"{'Total log entries':<40} {normal_stats['total_lines']:<20} {spatial_stats['total_lines']:<20}")
    
    # Clients
    print(f"{'Unique clients (all)':<40} {len(normal_stats['unique_clients']):<20} {len(spatial_stats['unique_clients']):<20}")
    print(f"{'Test clients only':<40} {len(normal_stats['test_clients']):<20} {len(spatial_stats['test_clients']):<20}")
    
    # Events
    print(f"{'Total connections':<40} {normal_stats['connections']:<20} {spatial_stats['connections']:<20}")
    print(f"{'Total disconnections':<40} {normal_stats['disconnections']:<20} {spatial_stats['disconnections']:<20}")
    print(f"{'Total publishes':<40} {normal_stats['publishes']:<20} {spatial_stats['publishes']:<20}")
    print(f"{'Total receives':<40} {normal_stats['receives']:<20} {spatial_stats['receives']:<20}")
    print(f"{'Errors':<40} {normal_stats['errors']:<20} {spatial_stats['errors']:<20}")
    
    # Message distribution
    if normal_stats['publishes'] > 0:
        normal_delivery_ratio = normal_stats['receives'] / normal_stats['publishes']
    else:
        normal_delivery_ratio = 0
    
    if spatial_stats['publishes'] > 0:
        spatial_delivery_ratio = spatial_stats['receives'] / spatial_stats['publishes']
    else:
        spatial_delivery_ratio = 0
    
    print(f"{'Delivery ratio (receives/publishes)':<40} {normal_delivery_ratio:<20.2f} {spatial_delivery_ratio:<20.2f}")
    
    # Duration
    normal_duration = calculate_duration(normal_stats['first_publish'], normal_stats['last_publish'])
    spatial_duration = calculate_duration(spatial_stats['first_publish'], spatial_stats['last_publish'])
    
    if normal_duration:
        print(f"{'Publish duration (seconds)':<40} {normal_duration:<20.1f} {spatial_duration:<20.1f}")
        print(f"{'Messages per second':<40} {normal_stats['publishes']/normal_duration:<20.2f} {spatial_stats['publishes']/spatial_duration:<20.2f}")
    
    # Expected vs actual
    print("\n" + "-"*80)
    print("DELIVERY ANALYSIS")
    print("-"*80)
    
    normal_expected = 100 * 10  # 100 messages * 10 subscribers
    spatial_expected = 100 * 10  # Same expectation (may vary with spatial filtering)
    
    print(f"{'Expected total receives':<40} {normal_expected:<20} {spatial_expected:<20}")
    print(f"{'Actual total receives':<40} {normal_stats['receives']:<20} {spatial_stats['receives']:<20}")
    
    normal_pct = (normal_stats['receives'] / normal_expected * 100) if normal_expected > 0 else 0
    spatial_pct = (spatial_stats['receives'] / spatial_expected * 100) if spatial_expected > 0 else 0
    
    print(f"{'Delivery completeness':<40} {normal_pct:<20.1f}% {spatial_pct:<20.1f}%")
    
    # Per-client breakdown
    print("\n" + "-"*80)
    print("PER-CLIENT RECEIVES")
    print("-"*80)
    
    print("\nNormal MQTT subscribers:")
    for client, count in sorted(normal_stats['receives_per_client'].items()):
        if 'subscriber' in client:
            print(f"  {client}: {count} messages")
    
    print("\nSpatial MQTT subscribers:")
    for client, count in sorted(spatial_stats['receives_per_client'].items()):
        if 'subscriber' in client:
            print(f"  {client}: {count} messages")
    
    print("\n" + "="*80)
    print("CONCLUSION")
    print("="*80)
    
    if normal_pct >= 95 and spatial_pct >= 95:
        print("✅ Both brokers delivered >95% of expected messages - GOOD")
    elif normal_pct >= 95:
        print("⚠️  Normal broker performed well, but spatial broker had delivery issues")
    elif spatial_pct >= 95:
        print("⚠️  Spatial broker performed well, but normal broker had delivery issues")
    else:
        print("❌ Both brokers had significant delivery issues - check client connections")
    
    if spatial_pct < normal_pct:
        reduction = normal_pct - spatial_pct
        print(f"\n📊 Spatial filtering reduced message delivery by {reduction:.1f}%")
        print("   (This is expected if subscribers are outside publish radius)")
    elif spatial_pct > normal_pct:
        print(f"\n⚠️  Spatial broker delivered MORE messages than normal - unexpected!")
    else:
        print(f"\n📊 Both brokers had similar delivery rates")
    
    print("="*80 + "\n")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 compare_performance.py <normal-log.jsonl> <spatial-log.jsonl>")
        sys.exit(1)
    
    normal_log = sys.argv[1]
    spatial_log = sys.argv[2]
    
    print("Comparing MQTT Broker Performance")
    print(f"Normal log: {normal_log}")
    print(f"Spatial log: {spatial_log}")
    
    normal_stats = analyze_log_file(normal_log)
    spatial_stats = analyze_log_file(spatial_log)
    
    print_comparison(normal_stats, spatial_stats)
