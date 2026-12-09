# box-01 — Small Office Web Server

**Difficulty:** Beginner
**Vulns:** 3 (SQL Injection, Exposed Files, Weak SSH)

Welcome to your first target! A small company left their web server misconfigured. Your goal is to find the 3 hidden flags and submit them. 

## Objective
Find the flags and submit them using the CLI:
python vf.py check box-01 "VF{...}"

## Hints
If you are stuck, don't worry! The CLI will provide you with hints when you boot the target. You can also read them below:
- **Flag 1 (Web Login):** Try entering ' OR '1'='1 in the username field. This is a classic SQL Injection.
- **Flag 2 (Backup):** Look at the URL. Is there a hidden /backup/ directory? Try accessing http://localhost:8080/backup/config.bak.
- **Flag 3 (SSH):** Connect via SSH using the credentials: admin and password password123. Once inside, try using sudo to read the root flag.
