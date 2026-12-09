# VulnForge v1.2.0 🚀

**Created by:** Anas Khashan

VulnForge is an open-source platform for practicing ethical hacking. It provides intentionally vulnerable targets (Docker containers) that you can download and run locally.

📢 **Join our Telegram Channel for updates and new challenges:**
👉 [VulnForge Official](https://t.me/VulnForge_Official)

## 🆕 What's New in v1.2.0
- **Major Stability Update:** Fixed 23 critical bugs reported by the community.
- **Real Validation:** Flags are now validated correctly via the FastAPI server.
- **Quality of Life:** Added `vf.py stop` command, fixed CLI help, and improved error handling.
- **Security Note:** Added best practices for using VMs.

## Quick Start

1. **Install Requirements:**
   Ensure you have [Docker Desktop](https://www.docker.com/products/docker-desktop/) and Python 3.10+ installed.

2. **Start the Validation Server:**
   `cd validation-server`
   `pip install -r requirements.txt`
   `python app.py`

3. **Start a Target (in a new terminal):**
   `python vf.py boot box-01`

4. **Submit Flags:**
   `python vf.py check box-01 "VF{your_flag_here}"`