#!/usr/bin/env python3
"""
Example Python script to analyze Aedes MQTT logs

This demonstrates how to:
- Load JSON or CSV logs
- Plot message throughput over time
- Analyze memory usage
- Calculate statistics
- Export results

Installation:
    pip install pandas matplotlib numpy
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import sys

def load_json_logs(filename):
    """Load JSONL log file into pandas DataFrame"""
    data = []
    with open(filename, 'r') as f:
        for line in f:
            if line.strip():
                try:
                    entry = json.loads(line)
                    # Flatten the entry
                    row = {
                        'timestamp': entry.get('timestamp'),
                        'unix_timestamp': entry.get('unix_timestamp'),
                        'uptime_ms': entry.get('uptime_ms'),
                        'component': entry.get('component'),
                        'type': entry.get('type'),
                    }
                    # Add data fields
                    if 'data' in entry:
                        row.update(entry['data'])
                    data.append(row)
                except json.JSONDecodeError:
                    continue
    
    df = pd.DataFrame(data)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def load_csv_logs(filename):
    """Load CSV log file into pandas DataFrame"""
    df = pd.read_csv(filename)
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def analyze_publisher_logs(df):
    """Analyze publisher logs"""
    pub_logs = df[df['type'] == 'PUBLISH'].copy()
    
    if pub_logs.empty:
        print("No PUBLISH logs found")
        return
    
    print("\n=== PUBLISHER ANALYSIS ===")
    print(f"Total messages sent: {len(pub_logs)}")
    print(f"Time span: {pub_logs['timestamp'].min()} to {pub_logs['timestamp'].max()}")
    
    # Calculate message rate (messages per second)
    if len(pub_logs) > 1:
        time_diff = (pub_logs['timestamp'].iloc[-1] - pub_logs['timestamp'].iloc[0]).total_seconds()
        if time_diff > 0:
            msg_rate = len(pub_logs) / time_diff
            print(f"Message rate: {msg_rate:.2f} msg/sec")
    
    # Analyze by topic
    if 'topic' in pub_logs.columns:
        print("\nMessages by topic:")
        print(pub_logs['topic'].value_counts())
    
    # Memory analysis
    mem_logs = df[df['type'] == 'MEMORY'].copy()
    if not mem_logs.empty:
        print("\n=== MEMORY USAGE ===")
        print(f"Avg free memory: {mem_logs['free_mb'].mean():.1f} MB")
        print(f"Max memory used: {mem_logs['used_mb'].max():.1f} MB")
        print(f"Avg memory used: {mem_logs['used_mb'].mean():.1f} MB")
        print(f"Max usage percent: {mem_logs['usage_percent'].max():.1f}%")
        print(f"Avg usage percent: {mem_logs['usage_percent'].mean():.1f}%")

def analyze_subscriber_logs(df):
    """Analyze subscriber logs"""
    recv_logs = df[df['type'] == 'RECEIVE'].copy()
    
    if recv_logs.empty:
        print("No RECEIVE logs found")
        return
    
    print("\n=== SUBSCRIBER ANALYSIS ===")
    print(f"Total messages received: {len(recv_logs)}")
    print(f"Time span: {recv_logs['timestamp'].min()} to {recv_logs['timestamp'].max()}")
    
    # Calculate message rate
    if len(recv_logs) > 1:
        time_diff = (recv_logs['timestamp'].iloc[-1] - recv_logs['timestamp'].iloc[0]).total_seconds()
        if time_diff > 0:
            msg_rate = len(recv_logs) / time_diff
            print(f"Message rate: {msg_rate:.2f} msg/sec")
    
    # Analyze by topic
    if 'topic' in recv_logs.columns:
        print("\nMessages by topic:")
        print(recv_logs['topic'].value_counts())
    
    # Memory analysis
    mem_logs = df[df['type'] == 'MEMORY'].copy()
    if not mem_logs.empty:
        print("\n=== MEMORY USAGE ===")
        print(f"Avg free memory: {mem_logs['free_mb'].mean():.1f} MB")
        print(f"Max memory used: {mem_logs['used_mb'].max():.1f} MB")
        print(f"Avg memory used: {mem_logs['used_mb'].mean():.1f} MB")

def analyze_broker_logs(df):
    """Analyze broker logs"""
    stats_logs = df[df['type'] == 'STATS'].copy()
    conn_logs = df[df['type'] == 'CONNECTION'].copy()
    
    print("\n=== BROKER ANALYSIS ===")
    
    if not conn_logs.empty:
        print(f"Total connect events: {len(conn_logs[conn_logs['action'] == 'CONNECT'])}")
        print(f"Total disconnect events: {len(conn_logs[conn_logs['action'] == 'DISCONNECT'])}")
    
    if not stats_logs.empty:
        print("\n--- Statistics Over Time ---")
        print(f"Peak connected clients: {stats_logs['connected_clients'].max()}")
        print(f"Total messages published: {stats_logs['total_published'].max()}")
        print(f"Total uptime: {stats_logs['uptime_seconds'].max()} seconds")

def plot_message_throughput(df, output_file='throughput.png'):
    """Plot message throughput over time"""
    pub_logs = df[df['type'] == 'PUBLISH'].copy()
    recv_logs = df[df['type'] == 'RECEIVE'].copy()
    
    if pub_logs.empty and recv_logs.empty:
        print("No publish/receive logs to plot")
        return
    
    fig, axes = plt.subplots(2, 1, figsize=(12, 8))
    
    # Publisher throughput
    if not pub_logs.empty:
        pub_logs_sorted = pub_logs.sort_values('timestamp')
        axes[0].plot(pub_logs_sorted['timestamp'], 
                    range(len(pub_logs_sorted)), 
                    'b-', label='Published')
        axes[0].set_xlabel('Time')
        axes[0].set_ylabel('Cumulative Messages')
        axes[0].set_title('Publisher: Cumulative Messages Over Time')
        axes[0].grid(True)
        axes[0].legend()
    
    # Subscriber throughput
    if not recv_logs.empty:
        recv_logs_sorted = recv_logs.sort_values('timestamp')
        axes[1].plot(recv_logs_sorted['timestamp'], 
                    range(len(recv_logs_sorted)), 
                    'g-', label='Received')
        axes[1].set_xlabel('Time')
        axes[1].set_ylabel('Cumulative Messages')
        axes[1].set_title('Subscriber: Cumulative Messages Over Time')
        axes[1].grid(True)
        axes[1].legend()
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=100)
    print(f"\n✓ Throughput plot saved to {output_file}")

def plot_memory_usage(df, output_file='memory.png'):
    """Plot memory usage over time"""
    mem_logs = df[df['type'] == 'MEMORY'].copy()
    
    if mem_logs.empty:
        print("No memory logs to plot")
        return
    
    mem_logs_sorted = mem_logs.sort_values('timestamp')
    
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(mem_logs_sorted['timestamp'], 
           mem_logs_sorted['free_mb'], 
           'b-', label='Free Memory', linewidth=2)
    ax.plot(mem_logs_sorted['timestamp'], 
           mem_logs_sorted['used_mb'], 
           'r-', label='Used Memory', linewidth=2)
    ax.fill_between(mem_logs_sorted['timestamp'], 
                    mem_logs_sorted['used_mb'], 
                    mem_logs_sorted['total_mb'], 
                    alpha=0.3, label='Total Memory')
    
    ax.set_xlabel('Time')
    ax.set_ylabel('Memory (MB)')
    ax.set_title('Memory Usage Over Time')
    ax.legend()
    ax.grid(True)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=100)
    print(f"✓ Memory plot saved to {output_file}")

def main(log_file):
    """Main analysis function"""
    print(f"Loading logs from: {log_file}")
    
    if log_file.endswith('.csv'):
        df = load_csv_logs(log_file)
    else:
        df = load_json_logs(log_file)
    
    if df.empty:
        print("Error: No valid logs found")
        sys.exit(1)
    
    print(f"Loaded {len(df)} log entries")
    print(f"Components: {df['component'].unique()}")
    print(f"Log types: {df['type'].unique()}")
    
    # Analyze by component
    for component in df['component'].unique():
        comp_df = df[df['component'] == component]
        
        if 'PUB' in component or 'PUBLISHER' in component:
            analyze_publisher_logs(comp_df)
        elif 'SUB' in component or 'SUBSCRIBER' in component:
            analyze_subscriber_logs(comp_df)
        elif 'BROKER' in component:
            analyze_broker_logs(comp_df)
    
    # Generate plots
    plot_message_throughput(df, f"{log_file.split('.')[0]}_throughput.png")
    plot_memory_usage(df, f"{log_file.split('.')[0]}_memory.png")
    
    print("\n✓ Analysis complete!")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        print("Usage: python3 analyze_logs.py <logfile.jsonl or logfile.csv>")
        sys.exit(1)
    
    main(sys.argv[1])
