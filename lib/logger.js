/**
 * Structured JSON Logger for Aedes MQTT monitoring
 * Outputs logs in JSON format for processing with Python, MATLAB, etc.
 */

var fs = require('fs');
var path = require('path');

function Logger(options) {
  options = options || {};
  this.component = options.component || 'UNKNOWN';
  this.outputFile = options.outputFile || null;
  this.useConsole = options.useConsole !== false; // default true
  this.startTime = Date.now();
}

Logger.prototype.log = function(type, data) {
  var entry = {
    timestamp: new Date().toISOString(),
    unix_timestamp: Date.now(),
    uptime_ms: Date.now() - this.startTime,
    component: this.component,
    type: type,
    data: data
  };

  var jsonStr = JSON.stringify(entry);

  if (this.useConsole) {
    console.log(jsonStr);
  }

  if (this.outputFile) {
    fs.appendFileSync(this.outputFile, jsonStr + '\n');
  }

  return entry;
};

Logger.prototype.logPublish = function(messageNum, topic, payload, clientId) {
  return this.log('PUBLISH', {
    message_number: messageNum,
    topic: topic,
    payload: payload ? payload.substring(0, 100) : null,
    payload_length: payload ? payload.length : 0,
    client_id: clientId
  });
};

Logger.prototype.logReceive = function(messageNum, topic, message) {
  return this.log('RECEIVE', {
    message_number: messageNum,
    topic: topic,
    message: message ? message.toString().substring(0, 100) : null,
    message_length: message ? message.length : 0
  });
};

Logger.prototype.logMemory = function(freeMem, totalMem, usagePercent) {
  return this.log('MEMORY', {
    free_mb: freeMem,
    total_mb: totalMem,
    used_mb: totalMem - freeMem,
    usage_percent: usagePercent
  });
};

Logger.prototype.logConnection = function(clientId, action, totalClients) {
  return this.log('CONNECTION', {
    client_id: clientId,
    action: action, // 'CONNECT' or 'DISCONNECT'
    total_connected: totalClients
  });
};

Logger.prototype.logSubscription = function(clientId, topics, action) {
  return this.log('SUBSCRIPTION', {
    client_id: clientId,
    topics: Array.isArray(topics) ? topics : [topics],
    action: action // 'SUBSCRIBE' or 'UNSUBSCRIBE'
  });
};

Logger.prototype.logStats = function(stats) {
  return this.log('STATS', stats);
};

Logger.prototype.logError = function(message, error) {
  return this.log('ERROR', {
    message: message,
    error: error ? error.message : null,
    stack: error ? error.stack : null
  });
};

Logger.prototype.logInfo = function(message, details) {
  return this.log('INFO', {
    message: message,
    details: details || {}
  });
};

module.exports = Logger;
