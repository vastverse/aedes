# Multi-stage build for Aedes MQTT broker
FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm ci --only=production

# Copy application files
COPY aedes.js ./
COPY lib ./lib

# Expose MQTT port
EXPOSE 1883

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD node -e "require('net').createConnection(1883, '127.0.0.1', function(){process.exit(0)})" || exit 1

# Start Aedes broker
CMD ["node", "-e", "require('./aedes.js').createServer().listen(1883, function() { console.log('Aedes MQTT Broker listening on port 1883') })"]
