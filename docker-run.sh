#!/bin/bash

# Docker run script for Aedes MQTT broker with pub/sub examples
# Usage: ./docker-run.sh [single|multi|build|stop|logs]

set -e

PROJECT_NAME="aedes-mqtt"
BROKER_IMAGE="${PROJECT_NAME}:broker"
PUB_IMAGE="${PROJECT_NAME}:publisher"
SUB_IMAGE="${PROJECT_NAME}:subscriber"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

function print_header() {
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}$1${NC}"
    echo -e "${GREEN}========================================${NC}"
}

function print_error() {
    echo -e "${RED}Error: $1${NC}"
}

function print_info() {
    echo -e "${YELLOW}Info: $1${NC}"
}

function build_images() {
    print_header "Building Docker Images"
    
    docker build -t "${BROKER_IMAGE}" -f Dockerfile .
    docker build -t "${PUB_IMAGE}" -f Dockerfile.pub .
    docker build -t "${SUB_IMAGE}" -f Dockerfile.sub .
    
    print_info "Images built successfully!"
}

function run_single() {
    print_header "Running Single Broker with 1 Publisher & 1 Subscriber"
    
    docker-compose -f docker-compose.yml -p "${PROJECT_NAME}" up -d
    
    print_info "Waiting for broker to be ready..."
    sleep 3
    
    print_info "Services started!"
    print_info "View logs: docker-compose -f docker-compose.yml logs -f"
}

function run_multi() {
    print_header "Running Multi-Instance Setup (3 Publishers, 3 Subscribers)"
    
    docker-compose -f docker-compose.multi.yml -p "${PROJECT_NAME}-multi" up -d
    
    print_info "Waiting for broker to be ready..."
    sleep 3
    
    print_info "Services started!"
    print_info "View logs: docker-compose -f docker-compose.multi.yml logs -f"
}

function stop_all() {
    print_header "Stopping All Containers"
    
    docker-compose -f docker-compose.yml -p "${PROJECT_NAME}" down || true
    docker-compose -f docker-compose.multi.yml -p "${PROJECT_NAME}-multi" down || true
    
    print_info "All containers stopped!"
}

function show_logs() {
    MODE=$1
    if [ "$MODE" == "multi" ]; then
        docker-compose -f docker-compose.multi.yml -p "${PROJECT_NAME}-multi" logs -f
    else
        docker-compose -f docker-compose.yml -p "${PROJECT_NAME}" logs -f
    fi
}

function show_status() {
    print_header "Docker Container Status"
    docker ps --filter name="${PROJECT_NAME}" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
}

function show_help() {
    echo "Aedes MQTT Docker Runner"
    echo ""
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  build           Build Docker images"
    echo "  single          Run single broker with 1 pub & 1 sub"
    echo "  multi           Run multi-instance (3 pubs, 3 subs)"
    echo "  stop            Stop all containers"
    echo "  logs [single|multi]   Show logs (default: single)"
    echo "  status          Show container status"
    echo "  help            Show this help message"
    echo ""
}

# Main script logic
case "${1:-help}" in
    build)
        build_images
        ;;
    single)
        build_images
        run_single
        show_status
        ;;
    multi)
        build_images
        run_multi
        show_status
        ;;
    stop)
        stop_all
        ;;
    logs)
        show_logs "${2:-single}"
        ;;
    status)
        show_status
        ;;
    help)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        show_help
        exit 1
        ;;
esac
