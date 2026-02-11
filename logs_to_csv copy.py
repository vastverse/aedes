#!/usr/bin/env python3
"""
Convert Aedes MQTT JSON logs to CSV format for analysis in Python/MATLAB

Usage:
    python3 logs_to_csv.py <input.jsonl> [output.csv]

Example:
    python3 logs_to_csv.py broker-logs.jsonl broker-logs.csv
    python3 logs_to_csv.py pub1-logs.jsonl pub1-logs.csv
    python3 logs_to_csv.py sub1-logs.jsonl sub1-logs.csv
"""

import json
import csv
import sys
from collections import defaultdict
from datetime import datetime

def json_to_csv(input_file, output_file=None):
    """Convert JSONL log file to CSV"""
    
    if output_file is None:
        output_file = input_file.replace('.jsonl', '.csv').replace('.log', '.csv') + '.csv'
    
    print(f"Reading from: {input_file}")
    print(f"Writing to: {output_file}")
    
    # Read all logs and organize by type
    logs_by_type = defaultdict(list)
    
    try:
        with open(input_file, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    log_entry = json.loads(line)
                    log_type = log_entry.get('type', 'UNKNOWN')
                    logs_by_type[log_type].append(log_entry)
                except json.JSONDecodeError as e:
                    print(f"Warning: Could not parse line {line_num}: {e}")
                    continue
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found")
        sys.exit(1)
    
    # Write CSV with all log types
    if logs_by_type:
        with open(output_file, 'w', newline='') as f:
            # Determine all possible fields across all entries
            all_fields = set()
            all_fields.update(['timestamp', 'unix_timestamp', 'uptime_ms', 'component', 'type'])
            
            for log_list in logs_by_type.values():
                for log in log_list:
                    if 'data' in log:
                        all_fields.update(log['data'].keys())
            
            all_fields = sorted(list(all_fields))
            
            writer = csv.DictWriter(f, fieldnames=all_fields)
            writer.writeheader()
            
            for log_list in logs_by_type.values():
                for log in log_list:
                    row = {
                        'timestamp': log.get('timestamp', ''),
                        'unix_timestamp': log.get('unix_timestamp', ''),
                        'uptime_ms': log.get('uptime_ms', ''),
                        'component': log.get('component', ''),
                        'type': log.get('type', '')
                    }
                    
                    if 'data' in log:
                        row.update(log['data'])
                    
                    writer.writerow(row)
        
        print(f"✓ Successfully converted {sum(len(v) for v in logs_by_type.values())} log entries")
        print(f"  Log types found: {', '.join(logs_by_type.keys())}")
    else:
        print("Error: No valid log entries found")
        sys.exit(1)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    json_to_csv(input_file, output_file)
