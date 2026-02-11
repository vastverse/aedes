# Docker MQTT Client
FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm install mqtt

# Copy client scripts
COPY docker-publisher.js docker-subscriber.js ./

# Make scripts executable
RUN chmod +x *.js

# Default command (can be overridden)
CMD ["node", "docker-publisher.js"]