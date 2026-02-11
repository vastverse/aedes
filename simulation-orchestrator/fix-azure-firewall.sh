#!/bin/bash

# Azure Network Security Group MQTT Port Fix
# Opens port 1883 for MQTT traffic

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NORMAL_ENV="$SCRIPT_DIR/../remote-testing/.env"

echo "🌐 Azure Network Security Group - MQTT Port Setup"
echo "=================================================="

if [ ! -f "$NORMAL_ENV" ]; then
    echo "❌ .env file not found: $NORMAL_ENV"
    exit 1
fi

# Source configuration
source "$NORMAL_ENV"

echo "📋 Configuration:"
echo "   Resource Group: $AZURE_RESOURCE_GROUP"
echo "   VM Name: $AZURE_VM_NAME"
echo "   Location: $AZURE_LOCATION"
echo "   MQTT Broker: $MQTT_BROKER_HOST"
echo ""

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo "❌ Azure CLI not found!"
    echo ""
    echo "🔧 Install Azure CLI:"
    echo "   macOS: brew install azure-cli"
    echo "   Or visit: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
    echo ""
    echo "📚 Alternative: Use Azure Portal to add NSG rule for port 1883"
    exit 1
fi

# Check if logged in to Azure
if ! az account show &> /dev/null; then
    echo "🔑 Not logged in to Azure. Logging in..."
    az login
fi

echo "🔍 Current Azure account:"
az account show --query "{Name:name, SubscriptionId:id}" --output table
echo ""

# Get VM details and NSG
echo "📊 Getting VM and Network Security Group details..."

VM_NIC=$(az vm show -g "$AZURE_RESOURCE_GROUP" -n "$AZURE_VM_NAME" --query "networkProfile.networkInterfaces[0].id" --output tsv)
if [ -z "$VM_NIC" ]; then
    echo "❌ Could not find VM network interface"
    exit 1
fi

NSG_ID=$(az network nic show --ids "$VM_NIC" --query "networkSecurityGroup.id" --output tsv)
if [ -z "$NSG_ID" ]; then
    echo "❌ No Network Security Group found for VM"
    exit 1
fi

NSG_NAME=$(basename "$NSG_ID")
NSG_RG=$(echo "$NSG_ID" | cut -d'/' -f5)

echo "   ✅ VM NIC: $(basename "$VM_NIC")"
echo "   ✅ NSG: $NSG_NAME (in $NSG_RG)"
echo ""

# Check current NSG rules
echo "🔍 Current NSG inbound rules for MQTT (port 1883):"
MQTT_RULES=$(az network nsg rule list -g "$NSG_RG" --nsg-name "$NSG_NAME" --query "[?destinationPortRange=='1883' || contains(destinationPortRanges, '1883')]" --output table)

if [ -z "$MQTT_RULES" ] || [ "$MQTT_RULES" = "[]" ]; then
    echo "   ❌ No MQTT port 1883 rule found"
    echo ""
    
    # Create MQTT rule
    echo "🔧 Creating NSG rule to allow MQTT traffic on port 1883..."
    
    az network nsg rule create \
        --resource-group "$NSG_RG" \
        --nsg-name "$NSG_NAME" \
        --name "AllowMQTT" \
        --protocol "Tcp" \
        --priority 1000 \
        --source-address-prefixes "*" \
        --source-port-ranges "*" \
        --destination-address-prefixes "*" \
        --destination-port-ranges 1883 \
        --access "Allow" \
        --direction "Inbound" \
        --description "Allow MQTT traffic"
    
    if [ $? -eq 0 ]; then
        echo "   ✅ MQTT rule created successfully!"
    else
        echo "   ❌ Failed to create MQTT rule"
        exit 1
    fi
else
    echo "$MQTT_RULES"
    echo "   ✅ MQTT rule already exists"
fi

# Also check for spatial broker port if configured
SPATIAL_ENV="$SCRIPT_DIR/../remote-testing/clients/.env.spatial"
if [ -f "$SPATIAL_ENV" ]; then
    echo ""
    echo "🌐 Checking spatial broker port 37777 (VAST)..."
    
    VAST_RULES=$(az network nsg rule list -g "$NSG_RG" --nsg-name "$NSG_NAME" --query "[?destinationPortRange=='37777' || contains(destinationPortRanges, '37777')]" --output table)
    
    if [ -z "$VAST_RULES" ] || [ "$VAST_RULES" = "[]" ]; then
        echo "   ❌ No VAST port 37777 rule found"
        
        # Ask user if they want to create VAST rule
        read -p "   🤔 Create rule for VAST spatial port 37777? (y/N): " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            echo "🔧 Creating NSG rule for VAST port 37777..."
            
            az network nsg rule create \
                --resource-group "$NSG_RG" \
                --nsg-name "$NSG_NAME" \
                --name "AllowVAST" \
                --protocol "Tcp" \
                --priority 1001 \
                --source-address-prefixes "*" \
                --source-port-ranges "*" \
                --destination-address-prefixes "*" \
                --destination-port-ranges 37777 \
                --access "Allow" \
                --direction "Inbound" \
                --description "Allow VAST spatial networking"
            
            if [ $? -eq 0 ]; then
                echo "   ✅ VAST rule created successfully!"
            else
                echo "   ❌ Failed to create VAST rule"
            fi
        fi
    else
        echo "$VAST_RULES"
        echo "   ✅ VAST rule already exists"
    fi
fi

echo ""
echo "🎉 NSG Configuration Complete!"
echo "=============================="

# Wait a moment for changes to propagate
echo "⏳ Waiting 5 seconds for changes to propagate..."
sleep 5

# Test connectivity
echo "🔍 Testing MQTT broker connectivity..."
cd "$SCRIPT_DIR"
./test-azure-brokers.sh

echo ""
echo "✅ Setup Complete!"
echo "=================="
echo "If connectivity test passed, you can now run:"
echo "   ./macbook-quickstart.sh --type local"
echo "   ./macbook-quickstart.sh --type docker"
echo ""
echo "📚 NSG Management Commands:"
echo "   List all rules: az network nsg rule list -g $NSG_RG --nsg-name $NSG_NAME --output table"
echo "   Delete rule: az network nsg rule delete -g $NSG_RG --nsg-name $NSG_NAME --name AllowMQTT"