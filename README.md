# VulnForge v1.2.1 🚀

**Created by:** Anas Khashan

VulnForge is an open-source platform for practicing ethical hacking with intentionally vulnerable Docker targets. Run the targets locally in an isolated lab environment.

## Choose your edition

| Edition | Status | Best for | Repository / Download |
|---|---|---|---|
| **VulnForge 1.2.1** | Stable | Ready-to-use beginner local labs | [Open repository](https://github.com/momoxmomox978-tech/vulnforge) · [Download ZIP](https://github.com/momoxmomox978-tech/vulnforge/archive/refs/heads/main.zip) |
| **PORTFORGE 1.0.0** | Initial setup / in development | Intermediate, single-port lab concept | [Open standalone repository](https://github.com/momoxmomox978-tech/PORTFORGE) · [Download source ZIP](https://github.com/momoxmomox978-tech/PORTFORGE/archive/refs/heads/main.zip) |

**PORTFORGE status:** PORTFORGE now has its own public repository and README. The runnable lab engine and challenge are still under development; the ZIP currently contains the project documentation, not a completed working tool. Releases will be published separately in the PORTFORGE repository.

📢 **Join our Telegram Channel for updates and new challenges:**  
👉 [VulnForge Official](https://t.me/VulnForge_Official)

## VulnForge 1.2.1 — What's New

- **Accurate progress tracking:** Each accepted flag is saved separately; a target is completed only after all its flags are solved.
- **Local-only target ports:** Docker services are published on `127.0.0.1`, not exposed to your network.
- **Safer validation API:** Strict request and flag-file validation, constant-time hash comparison, and no hash values in API responses.
- **Health endpoint:** Check the validation service at `http://127.0.0.1:8000/health`.
- **Reliable progress storage:** CLI progress writes are atomic and tolerate a damaged stats file.

## Quick Start — VulnForge 1.2.1

### Requirements
- Python 3.10+
- Docker Desktop or Docker Engine

### 1. Start the validation server
```bash
cd validation-server
pip install -r requirements.txt
python app.py
```

Confirm it is healthy by opening `http://127.0.0.1:8000/health`.

### 2. Start a target (in a new terminal)
```bash
python vf.py boot box-01
```

The target's web and SSH ports are bound to localhost only.

### 3. Submit flags
```bash
python vf.py check box-01 "VF{your_flag_here}"
```

Progress is stored locally in `~/.vulnforge/stats.json`. A target is marked complete only when every configured flag index has been submitted.

### 4. Stop a target
```bash
python vf.py stop box-01
```

## Safety

These targets are intentionally vulnerable and are for authorized local learning only. Keep Docker targets on loopback, do not expose their ports to public or shared networks, and use a disposable lab environment where possible.
