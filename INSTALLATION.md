# Installation & Troubleshooting Guide

## Your Situation

You're getting two errors:
1. **`docker: command not found`** - Docker is not installed
2. **`ModuleNotFoundError: No module named 'pandas'`** - Python packages are missing

This guide will help you fix both.

---

## 🔧 Quick Fix (2 Steps)

### Step 1: Install Docker and Python Dependencies

```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes
chmod +x setup-environment.sh
./setup-environment.sh
```

The script will:
- ✓ Check if Docker is installed
- ✓ Install Docker if needed (via Homebrew)
- ✓ Check if Python 3 is installed
- ✓ Install missing Python packages (pandas, matplotlib, numpy)

### Step 2: Run Your Test

```bash
python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100
docker-compose up
```

---

## 📋 Detailed Installation

### For macOS (Using Homebrew)

If you don't have Homebrew, install it first:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

#### 1. Install Docker

**Option A: Docker Desktop (Recommended)**
```bash
brew install --cask docker
```
Then open Docker Desktop from Applications.

**Option B: Docker CLI Only**
```bash
brew install docker docker-compose
```

#### 2. Install Python 3

```bash
brew install python3
```

#### 3. Install Python Packages

```bash
python3 -m pip install pandas matplotlib numpy
```

Or all at once:
```bash
python3 -m pip install pandas matplotlib numpy mqtt
```

#### 4. Verify Installation

```bash
# Check Docker
docker --version
docker ps

# Check Python
python3 --version
python3 -c "import pandas; print('pandas OK')"
python3 -c "import matplotlib; print('matplotlib OK')"
```

---

## 🐛 Troubleshooting

### Issue 1: "docker: command not found"

**Cause**: Docker is not installed

**Solutions**:

```bash
# Option 1: Use automatic installer
./setup-environment.sh

# Option 2: Manual installation
brew install --cask docker
# Then open Docker Desktop from Applications

# Option 3: Verify installation
which docker
docker --version
```

### Issue 2: "docker-compose: command not found"

**Cause**: docker-compose is not installed or outdated

**Solutions**:

```bash
# Install via Homebrew
brew install docker-compose

# Or install via pip
python3 -m pip install docker-compose

# Verify
docker-compose --version
```

### Issue 3: "Docker daemon is not running"

**Cause**: Docker Desktop is installed but not started

**Solutions**:

```bash
# On macOS, open Docker Desktop
open /Applications/Docker.app

# Wait 30 seconds for Docker to start, then test
docker ps

# Or start Docker from command line
sudo dockerd
```

### Issue 4: "ModuleNotFoundError: No module named 'pandas'"

**Cause**: Python packages not installed

**Solutions**:

```bash
# Install required packages
python3 -m pip install pandas matplotlib numpy

# Or install individually
python3 -m pip install pandas
python3 -m pip install matplotlib
python3 -m pip install numpy

# Verify
python3 -c "import pandas; print(pandas.__version__)"
python3 -c "import matplotlib; print(matplotlib.__version__)"
python3 -c "import numpy; print(numpy.__version__)"
```

### Issue 5: "Permission denied: ./docker-run.sh"

**Cause**: Script doesn't have execute permissions

**Solution**:

```bash
chmod +x docker-run.sh
chmod +x test-mqtt.sh
chmod +x generate_compose.py
chmod +x setup-environment.sh
```

### Issue 6: "Port 1883 already in use"

**Cause**: Another MQTT broker is running

**Solutions**:

```bash
# Stop all Docker containers
docker-compose down -v

# Or kill process on port 1883
lsof -i :1883
kill -9 <PID>
```

### Issue 7: "Cannot connect to Docker daemon"

**Cause**: Docker Desktop not running or permission issue

**Solutions**:

```bash
# Start Docker Desktop
open /Applications/Docker.app

# Wait 30 seconds, then test
docker ps

# If permission denied, try:
sudo docker ps
```

### Issue 8: "ModuleNotFoundError: No module named 'mqtt'"

**Cause**: mqtt-js package required by docker containers not installed in host

**Solution**: This is expected - the MQTT package is needed inside containers, not on your host.

---

## ✅ Complete Installation Checklist

Run these commands to verify everything is installed:

```bash
# Check Docker
docker --version          # Should show: Docker version X.X.X
docker ps                 # Should show running containers (may be empty)
docker-compose --version  # Should show: docker-compose version X.X.X

# Check Python
python3 --version         # Should show: Python 3.X.X

# Check Python packages
python3 -c "import pandas; print('✓ pandas')"
python3 -c "import matplotlib; print('✓ matplotlib')"
python3 -c "import numpy; print('✓ numpy')"
python3 -c "import json; print('✓ json')"

# Check project files
ls -la generate_compose.py
ls -la lib/logger.js
ls -la Dockerfile
```

**Expected output**:
```
✓ Docker version 20.10.x
✓ docker-compose version 1.29.x
✓ Python 3.9.x
✓ pandas
✓ matplotlib
✓ numpy
✓ json
```

---

## 🚀 Now You're Ready!

Once all prerequisites are installed:

```bash
cd /Users/vo/Documents/vast_dev/vast_js_experiments/aedes

# Generate test configuration
python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100

# Start the test
docker-compose up

# In another terminal, analyze results
python3 analyze_logs.py logs/pub1.jsonl
```

---

## 📊 System Requirements

For your test (2 publishers, 50 subscribers, 100 messages):

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Docker | 4.0+ | Desktop or CLI |
| Python | 3.7+ | Via Homebrew or system |
| RAM | 4+ GB | 30-50 MB per container |
| Disk | 500 MB free | For logs and Docker images |
| CPU | 2+ cores | For running multiple containers |

---

## 🔗 Useful Resources

- **Docker Installation**: https://docs.docker.com/get-docker/
- **Docker Desktop macOS**: https://docs.docker.com/desktop/install/mac-install/
- **Python Installation**: https://www.python.org/downloads/
- **Homebrew**: https://brew.sh/
- **pip Documentation**: https://pip.pypa.io/

---

## 💬 Still Having Issues?

Check these:

1. **Restart Docker**: Close and reopen Docker Desktop
2. **Update Homebrew**: `brew update && brew upgrade`
3. **Check Python path**: `which python3`
4. **Check Docker path**: `which docker`
5. **Check permissions**: `ls -la docker-run.sh` (should have x flag)

If you're still stuck, provide:
```bash
docker --version
python3 --version
python3 -c "import pandas" 2>&1
```

---

## Next Steps

1. Run: `./setup-environment.sh` (automatic setup)
2. Or manually install Docker and Python packages
3. Then: `python3 generate_compose.py --publishers 2 --subscribers 50 --messages 100`
4. Finally: `docker-compose up`
