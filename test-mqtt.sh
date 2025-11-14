#!/bin/bash
#
# test-mqtt.sh - Easy MQTT testing with one command
# Usage: ./test-mqtt.sh 2 50 100
#

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Default values
PUBLISHERS=${1:-2}
SUBSCRIBERS=${2:-50}
MESSAGES=${3:-100}
INTERVAL=${4:-1000}

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

print_header() {
    echo -e "${BLUE}╔════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║     AEDES MQTT DYNAMIC TEST RUNNER         ║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════╝${NC}"
}

print_config() {
    echo -e "${GREEN}Configuration:${NC}"
    echo "  Publishers:      $PUBLISHERS"
    echo "  Subscribers:     $SUBSCRIBERS"
    echo "  Messages/pub:    $MESSAGES"
    echo "  Interval:        ${INTERVAL}ms"
    echo "  Total messages:  $((PUBLISHERS * MESSAGES))"
    echo "  Total deliveries: $((PUBLISHERS * SUBSCRIBERS * MESSAGES))"
}

generate_config() {
    echo -e "\n${BLUE}[1/4] Generating docker-compose.yml...${NC}"
    cd "$SCRIPT_DIR"
    
    python3 generate_compose.py \
        --publishers "$PUBLISHERS" \
        --subscribers "$SUBSCRIBERS" \
        --messages "$MESSAGES" \
        --interval "$INTERVAL" \
        --output docker-compose.yml
    
    echo -e "${GREEN}✓ Generated${NC}"
}

cleanup_logs() {
    echo -e "\n${BLUE}[2/4] Cleaning up old logs...${NC}"
    cd "$SCRIPT_DIR"
    
    if [ -d logs ]; then
        rm -rf logs
    fi
    mkdir -p logs
    
    echo -e "${GREEN}✓ Cleaned${NC}"
}

run_test() {
    echo -e "\n${BLUE}[3/4] Starting test...${NC}"
    echo -e "${YELLOW}Containers starting. Waiting for publishers to finish (~$((MESSAGES / 60 + 2)) minutes)...${NC}\n"
    
    cd "$SCRIPT_DIR"
    
    # Start docker-compose and wait for it to finish
    docker-compose up
    
    echo -e "\n${GREEN}✓ Test completed${NC}"
}

cleanup_containers() {
    echo -e "\n${BLUE}[4/4] Cleaning up containers...${NC}"
    cd "$SCRIPT_DIR"
    
    docker-compose down
    
    echo -e "${GREEN}✓ Containers stopped${NC}"
}

show_results() {
    echo -e "\n${BLUE}════════════════════════════════════════════${NC}"
    echo -e "${GREEN}Test Results${NC}"
    echo -e "${BLUE}════════════════════════════════════════════${NC}\n"
    
    cd "$SCRIPT_DIR"
    
    # Count log lines
    if [ -d logs ]; then
        echo -e "${YELLOW}Log Files:${NC}"
        wc -l logs/*.jsonl 2>/dev/null || echo "No log files found"
        echo
    fi
    
    # Show summary statistics
    if [ -f logs/pub1.jsonl ]; then
        echo -e "${YELLOW}Publisher 1 Summary:${NC}"
        local pub_count=$(grep -c '"type":"PUBLISH"' logs/pub1.jsonl || echo 0)
        echo "  Published messages: $pub_count"
    fi
    
    if [ -f logs/sub1.jsonl ]; then
        echo -e "${YELLOW}Subscriber 1 Summary:${NC}"
        local sub_count=$(grep -c '"type":"RECEIVE"' logs/sub1.jsonl || echo 0)
        echo "  Received messages: $sub_count"
    fi
    
    if [ -f logs/broker.jsonl ]; then
        echo -e "${YELLOW}Broker Summary:${NC}"
        local conn_count=$(grep -c '"type":"CONNECTION"' logs/broker.jsonl || echo 0)
        echo "  Connection events: $conn_count"
    fi
    
    echo -e "\n${BLUE}════════════════════════════════════════════${NC}"
    echo -e "${GREEN}Next Steps:${NC}"
    echo "  1. Analyze: python3 analyze_logs.py logs/pub1.jsonl"
    echo "  2. Convert: python3 logs_to_csv.py logs/pub1.jsonl logs/pub1.csv"
    echo "  3. View:    open logs/pub1.csv (Excel/Numbers)"
    echo -e "${BLUE}════════════════════════════════════════════${NC}\n"
}

show_usage() {
    echo "Usage: $0 [publishers] [subscribers] [messages] [interval]"
    echo ""
    echo "Examples:"
    echo "  $0                    # Default: 2 publishers, 50 subscribers, 100 messages"
    echo "  $0 1 10 50           # Light load: 1 pub, 10 subs, 50 messages"
    echo "  $0 5 100 500 100     # Heavy load: 5 pubs, 100 subs, 500 messages, 100ms interval"
    echo ""
    echo "Common scenarios:"
    echo "  $0 1 10 50           # Light test (1 min)"
    echo "  $0 2 50 100          # Your test (2-3 min)"
    echo "  $0 5 100 500         # Heavy test (3-5 min)"
    echo ""
}

# Main execution
main() {
    # Validate inputs
    if ! [[ "$PUBLISHERS" =~ ^[0-9]+$ ]] || [ "$PUBLISHERS" -lt 1 ]; then
        echo -e "${RED}Error: publishers must be a positive number${NC}"
        show_usage
        exit 1
    fi
    
    if ! [[ "$SUBSCRIBERS" =~ ^[0-9]+$ ]] || [ "$SUBSCRIBERS" -lt 1 ]; then
        echo -e "${RED}Error: subscribers must be a positive number${NC}"
        show_usage
        exit 1
    fi
    
    if ! [[ "$MESSAGES" =~ ^[0-9]+$ ]] || [ "$MESSAGES" -lt 1 ]; then
        echo -e "${RED}Error: messages must be a positive number${NC}"
        show_usage
        exit 1
    fi
    
    if ! [[ "$INTERVAL" =~ ^[0-9]+$ ]] || [ "$INTERVAL" -lt 50 ]; then
        echo -e "${RED}Error: interval must be >= 50${NC}"
        show_usage
        exit 1
    fi
    
    # Check dependencies
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}Error: Docker not found. Please install Docker.${NC}"
        exit 1
    fi
    
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}Error: Python 3 not found. Please install Python 3.${NC}"
        exit 1
    fi
    
    # Run test
    print_header
    print_config
    
    # Ask for confirmation
    echo -e "\n${YELLOW}Ready to start test? (y/n)${NC} "
    read -r -t 5 confirmation || confirmation="y"
    
    if [[ ! "$confirmation" =~ ^[Yy] ]]; then
        echo -e "${RED}Test cancelled${NC}"
        exit 0
    fi
    
    # Execute test phases
    generate_config
    cleanup_logs
    run_test
    cleanup_containers
    show_results
}

# Run main function
main "$@"
