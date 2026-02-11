#!/usr/bin/env python3.11
"""
Analyze Aedes MQTT logs - auto-detects all publishers, subscribers, and brokers.

Usage:
    python3.11 analyze_logs.py <logfile.jsonl or logfile.csv>
    python3.11 analyze_logs.py --all                    # Analyze all logs in ./logs/
    python3.11 analyze_logs.py --all --dir /path/to/logs
    python3.11 analyze_logs.py --all --combined         # Combined analysis of all logs

Installation:
    pip install pandas matplotlib numpy
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
from pathlib import Path
import sys
import argparse
import re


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
    if not df.empty and 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
    return df


def load_csv_logs(filename):
    """Load CSV log file into pandas DataFrame"""
    df = pd.read_csv(filename)
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
    return df


def load_logs(filename):
    """Load logs from either JSONL or CSV file"""
    if filename.endswith('.csv'):
        return load_csv_logs(filename)
    else:
        return load_json_logs(filename)


def get_component_type(component):
    """Determine if component is publisher, subscriber, or broker"""
    if not component:
        return 'unknown'
    component = str(component).upper()
    if 'PUB' in component:
        return 'publisher'
    elif 'SUB' in component:
        return 'subscriber'
    elif 'BROKER' in component:
        return 'broker'
    return 'unknown'


def analyze_publisher_logs(df, component_name='Publisher'):
    """Analyze publisher logs"""
    pub_logs = df[df['type'] == 'PUBLISH'].copy()
    
    if pub_logs.empty:
        print(f"  No PUBLISH logs found")
        return {}
    
    stats = {
        'component': component_name,
        'type': 'publisher',
        'total_messages': len(pub_logs),
        'start_time': pub_logs['timestamp'].min(),
        'end_time': pub_logs['timestamp'].max(),
    }
    
    print(f"\n  === {component_name} ANALYSIS ===")
    print(f"  Total messages sent: {len(pub_logs)}")
    print(f"  Time span: {stats['start_time']} to {stats['end_time']}")
    
    # Calculate message rate
    if len(pub_logs) > 1:
        time_diff = (pub_logs['timestamp'].max() - pub_logs['timestamp'].min()).total_seconds()
        if time_diff > 0:
            stats['msg_rate'] = len(pub_logs) / time_diff
            print(f"  Message rate: {stats['msg_rate']:.2f} msg/sec")
    
    # Topics
    if 'topic' in pub_logs.columns:
        topic_counts = pub_logs['topic'].value_counts()
        stats['topics'] = topic_counts.to_dict()
        print(f"  Topics: {list(topic_counts.index)}")
    
    # Memory analysis
    analyze_memory(df, indent="  ")
    
    return stats


def analyze_subscriber_logs(df, component_name='Subscriber'):
    """Analyze subscriber logs"""
    recv_logs = df[df['type'] == 'RECEIVE'].copy()
    
    if recv_logs.empty:
        print(f"  No RECEIVE logs found")
        return {}
    
    stats = {
        'component': component_name,
        'type': 'subscriber',
        'total_messages': len(recv_logs),
        'start_time': recv_logs['timestamp'].min(),
        'end_time': recv_logs['timestamp'].max(),
    }
    
    print(f"\n  === {component_name} ANALYSIS ===")
    print(f"  Total messages received: {len(recv_logs)}")
    print(f"  Time span: {stats['start_time']} to {stats['end_time']}")
    
    # Calculate message rate
    if len(recv_logs) > 1:
        time_diff = (recv_logs['timestamp'].max() - recv_logs['timestamp'].min()).total_seconds()
        if time_diff > 0:
            stats['msg_rate'] = len(recv_logs) / time_diff
            print(f"  Message rate: {stats['msg_rate']:.2f} msg/sec")
    
    # Topics
    if 'topic' in recv_logs.columns:
        topic_counts = recv_logs['topic'].value_counts()
        stats['topics'] = topic_counts.to_dict()
        print(f"  Topics: {list(topic_counts.index)}")
    
    # Memory analysis
    analyze_memory(df, indent="  ")
    
    return stats


def analyze_broker_logs(df, component_name='Broker'):
    """Analyze broker logs"""
    stats_logs = df[df['type'] == 'STATS'].copy()
    conn_logs = df[df['type'] == 'CONNECTION'].copy()
    pub_logs = df[df['type'] == 'PUBLISH'].copy()
    sub_logs = df[df['type'] == 'SUBSCRIBE'].copy()
    
    stats = {
        'component': component_name,
        'type': 'broker',
    }
    
    print(f"\n  === {component_name} ANALYSIS ===")
    
    # Connection events
    if not conn_logs.empty and 'action' in conn_logs.columns:
        connects = len(conn_logs[conn_logs['action'] == 'CONNECT'])
        disconnects = len(conn_logs[conn_logs['action'] == 'DISCONNECT'])
        stats['connects'] = connects
        stats['disconnects'] = disconnects
        print(f"  Total CONNECT events: {connects}")
        print(f"  Total DISCONNECT events: {disconnects}")
        
        # Unique clients
        if 'client_id' in conn_logs.columns:
            unique_clients = conn_logs['client_id'].nunique()
            stats['unique_clients'] = unique_clients
            print(f"  Unique clients: {unique_clients}")
    
    # Subscription events
    if not sub_logs.empty:
        print(f"  Total SUBSCRIBE events: {len(sub_logs)}")
        stats['subscribe_events'] = len(sub_logs)
    
    # Publish events through broker
    if not pub_logs.empty:
        print(f"  Messages routed: {len(pub_logs)}")
        stats['messages_routed'] = len(pub_logs)
    
    # Stats logs
    if not stats_logs.empty:
        print(f"\n  --- Broker Statistics ---")
        if 'connected_clients' in stats_logs.columns:
            peak_clients = stats_logs['connected_clients'].max()
            stats['peak_connected_clients'] = peak_clients
            print(f"  Peak connected clients: {peak_clients}")
        if 'total_published' in stats_logs.columns:
            total_pub = stats_logs['total_published'].max()
            stats['total_published'] = total_pub
            print(f"  Total messages published: {total_pub}")
        if 'uptime_seconds' in stats_logs.columns:
            uptime = stats_logs['uptime_seconds'].max()
            stats['uptime_seconds'] = uptime
            print(f"  Total uptime: {uptime} seconds")
    
    # Memory analysis
    analyze_memory(df, indent="  ")
    
    return stats


def analyze_memory(df, indent=""):
    """Analyze memory usage from logs"""
    mem_logs = df[df['type'] == 'MEMORY'].copy()
    
    if mem_logs.empty:
        return None
    
    stats = {}
    print(f"\n{indent}--- Memory Usage ---")
    
    if 'free_mb' in mem_logs.columns:
        stats['avg_free_mb'] = mem_logs['free_mb'].mean()
        print(f"{indent}Avg free memory: {stats['avg_free_mb']:.1f} MB")
    
    if 'used_mb' in mem_logs.columns:
        stats['max_used_mb'] = mem_logs['used_mb'].max()
        stats['avg_used_mb'] = mem_logs['used_mb'].mean()
        print(f"{indent}Max memory used: {stats['max_used_mb']:.1f} MB")
        print(f"{indent}Avg memory used: {stats['avg_used_mb']:.1f} MB")
    
    if 'usage_percent' in mem_logs.columns:
        stats['max_usage_percent'] = mem_logs['usage_percent'].max()
        stats['avg_usage_percent'] = mem_logs['usage_percent'].mean()
        print(f"{indent}Max usage percent: {stats['max_usage_percent']:.1f}%")
        print(f"{indent}Avg usage percent: {stats['avg_usage_percent']:.1f}%")
    
    return stats


def plot_message_throughput(df, output_file='throughput.png', title_prefix=''):
    """Plot message throughput over time"""
    pub_logs = df[df['type'] == 'PUBLISH'].copy()
    recv_logs = df[df['type'] == 'RECEIVE'].copy()
    
    if pub_logs.empty and recv_logs.empty:
        print("No publish/receive logs to plot")
        return
    
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))
    
    # Publisher throughput
    if not pub_logs.empty:
        pub_logs_sorted = pub_logs.sort_values('timestamp')
        
        # Group by component if multiple
        if 'component' in pub_logs.columns:
            for comp in pub_logs_sorted['component'].unique():
                comp_data = pub_logs_sorted[pub_logs_sorted['component'] == comp]
                axes[0].plot(comp_data['timestamp'], 
                            range(len(comp_data)), 
                            label=comp, alpha=0.8)
        else:
            axes[0].plot(pub_logs_sorted['timestamp'], 
                        range(len(pub_logs_sorted)), 
                        'b-', label='Published')
        
        axes[0].set_xlabel('Time')
        axes[0].set_ylabel('Cumulative Messages')
        axes[0].set_title(f'{title_prefix}Publisher: Cumulative Messages Over Time')
        axes[0].grid(True, alpha=0.3)
        axes[0].legend(loc='upper left', fontsize=8)
    
    # Subscriber throughput
    if not recv_logs.empty:
        recv_logs_sorted = recv_logs.sort_values('timestamp')
        
        # Group by component if multiple
        if 'component' in recv_logs.columns:
            for comp in recv_logs_sorted['component'].unique():
                comp_data = recv_logs_sorted[recv_logs_sorted['component'] == comp]
                axes[1].plot(comp_data['timestamp'], 
                            range(len(comp_data)), 
                            label=comp, alpha=0.8)
        else:
            axes[1].plot(recv_logs_sorted['timestamp'], 
                        range(len(recv_logs_sorted)), 
                        'g-', label='Received')
        
        axes[1].set_xlabel('Time')
        axes[1].set_ylabel('Cumulative Messages')
        axes[1].set_title(f'{title_prefix}Subscriber: Cumulative Messages Over Time')
        axes[1].grid(True, alpha=0.3)
        axes[1].legend(loc='upper left', fontsize=8)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=150)
    plt.close()
    print(f"✓ Throughput plot saved to {output_file}")


def plot_memory_usage(df, output_file='memory.png', title_prefix=''):
    """Plot memory usage over time"""
    mem_logs = df[df['type'] == 'MEMORY'].copy()
    
    if mem_logs.empty:
        print("No memory logs to plot")
        return
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    # Group by component if multiple
    if 'component' in mem_logs.columns:
        components = mem_logs['component'].unique()
        colors = plt.cm.tab10(np.linspace(0, 1, len(components)))
        
        for comp, color in zip(components, colors):
            comp_data = mem_logs[mem_logs['component'] == comp].sort_values('timestamp')
            if 'used_mb' in comp_data.columns:
                ax.plot(comp_data['timestamp'], 
                       comp_data['used_mb'], 
                       label=f'{comp} (used)', 
                       color=color, alpha=0.8)
    else:
        mem_logs_sorted = mem_logs.sort_values('timestamp')
        if 'free_mb' in mem_logs_sorted.columns:
            ax.plot(mem_logs_sorted['timestamp'], 
                   mem_logs_sorted['free_mb'], 
                   'b-', label='Free Memory', linewidth=2)
        if 'used_mb' in mem_logs_sorted.columns:
            ax.plot(mem_logs_sorted['timestamp'], 
                   mem_logs_sorted['used_mb'], 
                   'r-', label='Used Memory', linewidth=2)
    
    ax.set_xlabel('Time')
    ax.set_ylabel('Memory (MB)')
    ax.set_title(f'{title_prefix}Memory Usage Over Time')
    ax.legend(loc='upper right', fontsize=8)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=150)
    plt.close()
    print(f"✓ Memory plot saved to {output_file}")


def analyze_single_file(log_file, generate_plots=True):
    """Analyze a single log file"""
    print(f"\n{'='*60}")
    print(f"Analyzing: {log_file}")
    print('='*60)
    
    df = load_logs(log_file)
    
    if df.empty:
        print("Error: No valid logs found")
        return None
    
    print(f"Loaded {len(df)} log entries")
    
    if 'component' in df.columns:
        print(f"Components: {df['component'].unique().tolist()}")
    if 'type' in df.columns:
        print(f"Log types: {df['type'].unique().tolist()}")
    
    all_stats = []
    
    # Analyze by component
    if 'component' in df.columns:
        for component in df['component'].unique():
            if pd.isna(component):
                continue
            comp_df = df[df['component'] == component]
            comp_type = get_component_type(component)
            
            if comp_type == 'publisher':
                stats = analyze_publisher_logs(comp_df, component)
            elif comp_type == 'subscriber':
                stats = analyze_subscriber_logs(comp_df, component)
            elif comp_type == 'broker':
                stats = analyze_broker_logs(comp_df, component)
            else:
                print(f"\n  Unknown component type: {component}")
                stats = {}
            
            if stats:
                all_stats.append(stats)
    
    # Generate plots
    if generate_plots:
        base_name = Path(log_file).stem
        plot_message_throughput(df, f"{base_name}_throughput.png")
        plot_memory_usage(df, f"{base_name}_memory.png")
    
    return {'dataframe': df, 'stats': all_stats}


def analyze_all_logs(directory, combined=False):
    """Analyze all log files in a directory"""
    dir_path = Path(directory)
    if not dir_path.exists():
        print(f"Error: Directory '{directory}' not found.")
        sys.exit(1)
    
    # Find all log files
    log_files = list(dir_path.glob('*.jsonl')) + list(dir_path.glob('*.csv'))
    
    if not log_files:
        print(f"No log files found in '{directory}'")
        sys.exit(1)
    
    print(f"Found {len(log_files)} log files in '{directory}'")
    print("="*60)
    
    all_results = []
    all_dataframes = []
    
    for log_file in sorted(log_files):
        result = analyze_single_file(str(log_file), generate_plots=not combined)
        if result:
            all_results.append(result)
            all_dataframes.append(result['dataframe'])
    
    # Combined analysis
    if combined and all_dataframes:
        print(f"\n{'='*60}")
        print("COMBINED ANALYSIS - ALL LOGS")
        print('='*60)
        
        combined_df = pd.concat(all_dataframes, ignore_index=True)
        print(f"Total log entries: {len(combined_df)}")
        
        # Summary statistics
        generate_summary_report(combined_df, all_results, directory)
        
        # Combined plots
        plot_message_throughput(combined_df, f"{directory}/combined_throughput.png", "Combined: ")
        plot_memory_usage(combined_df, f"{directory}/combined_memory.png", "Combined: ")
        plot_component_comparison(combined_df, f"{directory}/component_comparison.png")
    
    return all_results


def generate_summary_report(df, results, output_dir):
    """Generate a summary report of all logs"""
    
    print("\n" + "="*60)
    print("SUMMARY REPORT")
    print("="*60)
    
    # Collect all stats
    publishers = []
    subscribers = []
    brokers = []
    
    for result in results:
        for stat in result.get('stats', []):
            if stat.get('type') == 'publisher':
                publishers.append(stat)
            elif stat.get('type') == 'subscriber':
                subscribers.append(stat)
            elif stat.get('type') == 'broker':
                brokers.append(stat)
    
    # Publisher summary
    if publishers:
        print(f"\n--- PUBLISHERS ({len(publishers)} found) ---")
        total_pub_messages = sum(p.get('total_messages', 0) for p in publishers)
        avg_pub_rate = np.mean([p.get('msg_rate', 0) for p in publishers if p.get('msg_rate')])
        print(f"  Total messages sent (all publishers): {total_pub_messages}")
        print(f"  Average publish rate: {avg_pub_rate:.2f} msg/sec")
        
        # List each publisher
        for p in sorted(publishers, key=lambda x: x.get('component', '')):
            rate = p.get('msg_rate', 0)
            print(f"    {p.get('component')}: {p.get('total_messages', 0)} messages ({rate:.2f} msg/sec)")
    
    # Subscriber summary
    if subscribers:
        print(f"\n--- SUBSCRIBERS ({len(subscribers)} found) ---")
        total_recv_messages = sum(s.get('total_messages', 0) for s in subscribers)
        avg_recv_rate = np.mean([s.get('msg_rate', 0) for s in subscribers if s.get('msg_rate')])
        print(f"  Total messages received (all subscribers): {total_recv_messages}")
        print(f"  Average receive rate: {avg_recv_rate:.2f} msg/sec")
        
        # Top 10 subscribers by message count
        sorted_subs = sorted(subscribers, key=lambda x: x.get('total_messages', 0), reverse=True)
        print(f"\n  Top 10 subscribers by message count:")
        for s in sorted_subs[:10]:
            rate = s.get('msg_rate', 0)
            print(f"    {s.get('component')}: {s.get('total_messages', 0)} messages ({rate:.2f} msg/sec)")
        
        if len(sorted_subs) > 10:
            print(f"    ... and {len(sorted_subs) - 10} more subscribers")
    
    # Broker summary
    if brokers:
        print(f"\n--- BROKERS ({len(brokers)} found) ---")
        for b in brokers:
            print(f"  {b.get('component')}:")
            if 'connects' in b:
                print(f"    Connections: {b.get('connects')} connects, {b.get('disconnects')} disconnects")
            if 'unique_clients' in b:
                print(f"    Unique clients: {b.get('unique_clients')}")
            if 'peak_connected_clients' in b:
                print(f"    Peak concurrent clients: {b.get('peak_connected_clients')}")
            if 'total_published' in b:
                print(f"    Total messages routed: {b.get('total_published')}")
    
    # Message delivery analysis
    if publishers and subscribers:
        print(f"\n--- MESSAGE DELIVERY ANALYSIS ---")
        expected_per_subscriber = total_pub_messages
        print(f"  Messages published: {total_pub_messages}")
        print(f"  Expected per subscriber: {expected_per_subscriber}")
        print(f"  Total received (all subscribers): {total_recv_messages}")
        
        if len(subscribers) > 0:
            avg_received = total_recv_messages / len(subscribers)
            delivery_rate = (avg_received / expected_per_subscriber * 100) if expected_per_subscriber > 0 else 0
            print(f"  Average received per subscriber: {avg_received:.1f}")
            print(f"  Delivery rate: {delivery_rate:.1f}%")
    
    # Save summary to file
    summary_file = Path(output_dir) / "analysis_summary.txt"
    with open(summary_file, 'w') as f:
        f.write("MQTT LOG ANALYSIS SUMMARY\n")
        f.write("="*60 + "\n")
        f.write(f"Generated: {datetime.now().isoformat()}\n\n")
        
        f.write(f"Publishers: {len(publishers)}\n")
        f.write(f"Subscribers: {len(subscribers)}\n")
        f.write(f"Brokers: {len(brokers)}\n\n")
        
        if publishers:
            f.write(f"Total messages published: {total_pub_messages}\n")
        if subscribers:
            f.write(f"Total messages received: {total_recv_messages}\n")
            f.write(f"Average per subscriber: {total_recv_messages/len(subscribers):.1f}\n")
    
    print(f"\n✓ Summary saved to {summary_file}")


def plot_component_comparison(df, output_file='component_comparison.png'):
    """Create comparison plots for all components"""
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # 1. Messages per component (publishers)
    pub_logs = df[df['type'] == 'PUBLISH']
    if not pub_logs.empty and 'component' in pub_logs.columns:
        pub_counts = pub_logs.groupby('component').size().sort_values(ascending=True)
        ax = axes[0, 0]
        
        # Limit to top 20 for readability
        if len(pub_counts) > 20:
            pub_counts = pub_counts.tail(20)
        
        pub_counts.plot(kind='barh', ax=ax, color='steelblue')
        ax.set_xlabel('Messages Published')
        ax.set_ylabel('Publisher')
        ax.set_title('Messages per Publisher')
        ax.grid(True, alpha=0.3)
    
    # 2. Messages per component (subscribers)
    recv_logs = df[df['type'] == 'RECEIVE']
    if not recv_logs.empty and 'component' in recv_logs.columns:
        recv_counts = recv_logs.groupby('component').size().sort_values(ascending=True)
        ax = axes[0, 1]
        
        # Limit to top 20 for readability
        if len(recv_counts) > 20:
            recv_counts = recv_counts.tail(20)
        
        recv_counts.plot(kind='barh', ax=ax, color='forestgreen')
        ax.set_xlabel('Messages Received')
        ax.set_ylabel('Subscriber')
        ax.set_title('Messages per Subscriber (Top 20)')
        ax.grid(True, alpha=0.3)
    
    # 3. Message rate over time (aggregated)
    ax = axes[1, 0]
    if not pub_logs.empty:
        pub_logs_sorted = pub_logs.sort_values('timestamp')
        # Resample to per-second counts
        pub_logs_sorted = pub_logs_sorted.set_index('timestamp')
        pub_rate = pub_logs_sorted.resample('1S').size()
        pub_rate.plot(ax=ax, label='Published', alpha=0.7, color='steelblue')
    
    if not recv_logs.empty:
        recv_logs_sorted = recv_logs.sort_values('timestamp')
        recv_logs_sorted = recv_logs_sorted.set_index('timestamp')
        recv_rate = recv_logs_sorted.resample('1S').size()
        recv_rate.plot(ax=ax, label='Received', alpha=0.7, color='forestgreen')
    
    ax.set_xlabel('Time')
    ax.set_ylabel('Messages per Second')
    ax.set_title('Message Throughput Over Time')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 4. Memory usage comparison
    mem_logs = df[df['type'] == 'MEMORY']
    ax = axes[1, 1]
    if not mem_logs.empty and 'component' in mem_logs.columns and 'used_mb' in mem_logs.columns:
        mem_avg = mem_logs.groupby('component')['used_mb'].mean().sort_values(ascending=True)
        
        # Limit to top 20
        if len(mem_avg) > 20:
            mem_avg = mem_avg.tail(20)
        
        mem_avg.plot(kind='barh', ax=ax, color='coral')
        ax.set_xlabel('Average Memory Used (MB)')
        ax.set_ylabel('Component')
        ax.set_title('Average Memory Usage per Component (Top 20)')
        ax.grid(True, alpha=0.3)
    else:
        ax.text(0.5, 0.5, 'No memory data available', ha='center', va='center', transform=ax.transAxes)
        ax.set_title('Memory Usage (No Data)')
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=150)
    plt.close()
    print(f"✓ Component comparison plot saved to {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Analyze Aedes MQTT logs - auto-detects all components',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python3.11 analyze_logs.py logs/broker.jsonl
    python3.11 analyze_logs.py logs/broker.csv
    python3.11 analyze_logs.py --all
    python3.11 analyze_logs.py --all --dir /path/to/logs
    python3.11 analyze_logs.py --all --combined
        """
    )
    
    parser.add_argument('logfile', nargs='?', help='Log file to analyze (.jsonl or .csv)')
    parser.add_argument('--all', action='store_true', 
                        help='Analyze all log files in directory')
    parser.add_argument('--dir', default='./logs', 
                        help='Directory containing log files (default: ./logs)')
    parser.add_argument('--combined', action='store_true',
                        help='Generate combined analysis and plots for all logs')
    parser.add_argument('--no-plots', action='store_true',
                        help='Skip generating plot images')
    
    args = parser.parse_args()
    
    if args.all:
        analyze_all_logs(args.dir, combined=args.combined)
    elif args.logfile:
        analyze_single_file(args.logfile, generate_plots=not args.no_plots)
    else:
        parser.print_help()
        sys.exit(1)
    
    print("\n✓ Analysis complete!")


if __name__ == '__main__':
    main()