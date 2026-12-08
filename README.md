# VulnForge

**Created by:** Anas Khashan

VulnForge is an open-source platform for practicing ethical hacking and penetration testing. It provides intentionally vulnerable targets (Docker containers) that you can download and run locally.

## For Beginners
This repository currently features **Beginner-friendly** targets. 
Our first target, **box-01**, is designed specifically for those who are just starting their journey in cybersecurity. It includes:
- 3 easy-to-find flags.
- In-game hints displayed right in your terminal when you boot the target.
- Classic vulnerabilities (SQL Injection, Exposed Files, Weak SSH).

## Quick Start

1. **Install Requirements:**
   Ensure you have [Docker Desktop](https://www.docker.com/products/docker-desktop/) and Python 3.10+ installed.

2. **Clone the repository:**
   `git clone https://github.com/momoxmomox978-tech/vulnforge.git`
   `cd vulnforge`

3. **List available targets:**
   `python vf.py list`

4. **Start the beginner target:**
   `python vf.py boot box-01`
   *(The tool will automatically build and start the target. It will also print hints for beginners).*

5. **Hack the target:**
   Open your browser and go to `http://localhost:8080` or connect via SSH on port 2222.

## How to Submit Flags
Once you find a flag (e.g., `VF{easy_b01_...}`), submit it using:
`python vf.py check box-01 "VF{...}"`

## EULA
By using this platform, you agree to the terms in [EULA.md](EULA.md).
