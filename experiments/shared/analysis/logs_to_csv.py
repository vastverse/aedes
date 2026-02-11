#!/usr/bin/env python3.11
"""
Convert JSONL log files to CSV format.

Usage: 
    python3.11 logs_to_csv.py <input.jsonl> <output.csv>
    python3.11 logs_to_csv.py --all              # Convert all .jsonl files in ./logs/
    python3.11 logs_to_csv.py --all --dir /path  # Convert all .jsonl files in specified dir
"""

import json
import csv
import sys
from pathlib import Path
import argparse


def flatten_dict(d, parent_key='', sep='_'):
    """Flatten nested dictionaries."""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        elif isinstance(v, list):
            items.append((new_key, json.dumps(v)))
        else:
            items.append((new_key, v))
    return dict(items)


def jsonl_to_csv(input_file: str, output_file: str) -> bool:
    """Convert a JSONL file to CSV format."""
    
    input_path = Path(input_file)
    
    if not input_path.exists():
        print(f"  Error: Input file '{input_file}' not found.")
        return False
    
    # Check if file is empty
    if input_path.stat().st_size == 0:
        print(f"  Warning: '{input_file}' is empty, skipping.")
        return False
    
    rows = []
    all_keys = set()
    skipped_lines = 0
    
    # First pass: read all JSON objects and collect all keys
    with open(input_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            
            try:
                data = json.loads(line)
                # Flatten nested 'data' field if present
                if 'data' in data and isinstance(data['data'], dict):
                    nested_data = data.pop('data')
                    data.update(nested_data)
                
                flattened = flatten_dict(data)
                all_keys.update(flattened.keys())
                rows.append(flattened)
            except json.JSONDecodeError:
                skipped_lines += 1
                continue
    
    if not rows:
        print(f"  Warning: No valid JSON data found in '{input_file}'.")
        return False
    
    # Sort keys for consistent column order
    priority_keys = [
        'timestamp', 'unix_timestamp', 'uptime_ms', 'level',
        'component', 'event', 'type', 'message', 'topic',
        'client_id', 'message_number', 'action',
        'connected_clients', 'total_published', 'total_received',
        'free_mb', 'used_mb', 'total_mb', 'usage_percent'
    ]
    sorted_keys = []
    
    remaining_keys = set(all_keys)
    for key in priority_keys:
        if key in remaining_keys:
            sorted_keys.append(key)
            remaining_keys.remove(key)
    
    sorted_keys.extend(sorted(remaining_keys))
    
    # Write CSV
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=sorted_keys, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    
    status = f"({len(rows)} rows"
    if skipped_lines > 0:
        status += f", {skipped_lines} skipped"
    status += ")"
    
    print(f"  ✓ {input_file} -> {output_file} {status}")
    return True


def convert_all_in_directory(directory: str) -> None:
    """Convert all JSONL files in a directory to CSV."""
    dir_path = Path(directory)
    
    if not dir_path.exists():
        print(f"Error: Directory '{directory}' not found.")
        sys.exit(1)
    
    jsonl_files = list(dir_path.glob('*.jsonl'))
    
    if not jsonl_files:
        print(f"No .jsonl files found in '{directory}'")
        sys.exit(1)
    
    print(f"Found {len(jsonl_files)} JSONL files in '{directory}'")
    print("-" * 50)
    
    success_count = 0
    for jsonl_file in sorted(jsonl_files):
        csv_file = jsonl_file.with_suffix('.csv')
        if jsonl_to_csv(str(jsonl_file), str(csv_file)):
            success_count += 1
    
    print("-" * 50)
    print(f"✓ Converted {success_count}/{len(jsonl_files)} files")


def main():
    parser = argparse.ArgumentParser(
        description='Convert JSONL log files to CSV format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python3.11 logs_to_csv.py logs/broker.jsonl logs/broker.csv
    python3.11 logs_to_csv.py --all
    python3.11 logs_to_csv.py --all --dir /path/to/logs
        """
    )
    
    parser.add_argument('input', nargs='?', help='Input JSONL file')
    parser.add_argument('output', nargs='?', help='Output CSV file')
    parser.add_argument('--all', action='store_true', 
                        help='Convert all .jsonl files in directory')
    parser.add_argument('--dir', default='./logs', 
                        help='Directory containing JSONL files (default: ./logs)')
    
    args = parser.parse_args()
    
    if args.all:
        convert_all_in_directory(args.dir)
    elif args.input and args.output:
        if not jsonl_to_csv(args.input, args.output):
            sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()