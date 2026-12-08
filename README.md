# VulnForge v1.1.0 🚀

**Created by:** Anas Khashan

VulnForge is an open-source platform for practicing ethical hacking and penetration testing. It provides intentionally vulnerable targets (Docker containers) that you can download and run locally.

📢 **Join our Telegram Channel for updates and new challenges:**
👉 [VulnForge Official](https://t.me/VulnForge_Official)

## 🆕 What's New in v1.1.0
- **Real Flag Validation:** Integrated with a FastAPI validation server. No more fake flags!
- **Progress Tracking:** New `vf.py stats` command to track your completed targets.
- **Security Fixes:** Removed hardcoded passwords from public files. Replaced insecure `shell=True` with safe subprocess lists.
- **Better Error Handling:** Improved messages when Docker is not running or connection fails.

## Quick Start

1. **Install Requirements:**
   Ensure you have [Docker Desktop](https://www.docker.com/products/docker-desktop/) and Python 3.10+ installed.

2. **Start the Validation Server:**
   `cd validation-server`
   `pip install fastapi uvicorn`
   `python app.py`

3. **Start a Target (in a new terminal):**
   `python vf.py boot box-01`

4. **Submit Flags:**
   `python vf.py check box-01 "VF{your_flag_here}"`
