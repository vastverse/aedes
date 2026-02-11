#!/bin/bash
# Complete workflow: Export logs, convert to CSV, and analyze

set -e

LOGS_DIR="./logs"

echo "=========================================="
echo "MQTT LOG ANALYSIS WORKFLOW"
echo "=========================================="

# Step 1: Export Docker logs
echo ""
echo "Step 1: Exporting Docker logs..."
echo "------------------------------------------"

mkdir -p "$LOGS_DIR"

services=$(docker compose ps --services 2>/dev/null)

if [ -z "$services" ]; then
    echo "Warning: No running services found. Checking for existing logs..."
else
    echo "Found services: $(echo $services | tr '\n' ' ')"
    
    for service in $services; do
        echo -n "  Exporting ${service}... "
        docker compose logs --no-color "$service" 2>/dev/null | sed 's/^[^|]*| //' > "${LOGS_DIR}/${service}.jsonl"
        
        if [ -s "${LOGS_DIR}/${service}.jsonl" ]; then
            lines=$(wc -l < "${LOGS_DIR}/${service}.jsonl")
            echo "✓ ($lines lines)"
        else
            echo "⚠ (empty, removing)"
            rm -f "${LOGS_DIR}/${service}.jsonl"
        fi
    done
fi

# Step 2: Convert JSONL to CSV
echo ""
echo "Step 2: Converting JSONL to CSV..."
echo "------------------------------------------"

python3.11 logs_to_csv.py --all --dir "$LOGS_DIR"

# Step 3: Analyze logs
echo ""
echo "Step 3: Analyzing logs..."
echo "------------------------------------------"

python3.11 analyze_logs.py --all --dir "$LOGS_DIR" --combined

echo ""
echo "=========================================="
echo "WORKFLOW COMPLETE"
echo "=========================================="
echo ""
echo "Output files:"
echo "  - Log files: ${LOGS_DIR}/*.jsonl"
echo "  - CSV files: ${LOGS_DIR}/*.csv"
echo "  - Summary: ${LOGS_DIR}/analysis_summary.txt"
echo "  - Plots: ${LOGS_DIR}/*_throughput.png"
echo "  - Plots: ${LOGS_DIR}/*_memory.png"
echo "  - Plots: ${LOGS_DIR}/component_comparison.png"
echo ""
ls -lh ${LOGS_DIR}/*.png 2>/dev/null || echo "No plot files generated"