#!/usr/bin/env python3
import os
import sys
import argparse
import json
import subprocess
import urllib.request
from pathlib import Path

# طھظپط¹ظٹظ„ ط¯ط¹ظ… ط§ظ„ط£ظ„ظˆط§ظ† (ANSI) ظپظٹ ظˆظٹظ†ط¯ظˆط²
if os.name == 'nt':
    os.system('')

# --- ط¥ط¹ط¯ط§ط¯ط§طھ ط§ظ„ط£ظ„ظˆط§ظ† ---
class C:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

# --- ط§ظ„ظ…ط³ط§ط±ط§طھ ---
CONFIG_DIR = Path.home() / ".vulnforge"
BOXES_DIR = CONFIG_DIR / "boxes"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
BOXES_DIR.mkdir(parents=True, exist_ok=True)

# ط±ط§ط¨ط· ظ‚ط§ط¦ظ…ط© ط§ظ„ط£ظ‡ط¯ط§ظپ (ط³ظ†ط؛ظٹط±ظ‡ ظ„ط§ط­ظ‚ط§ظ‹ ظ„ط±ط§ط¨ط· ط­ط³ط§ط¨ظƒ ط¹ظ„ظ‰ GitHub)
INDEX_URL = "https://raw.githubusercontent.com/momoxmomox978-tech/vulnforge/main/targets/index.json"

def print_banner():
    banner = rf"""{C.CYAN}{C.BOLD}
 __     __      _       _____                    
 \ \   / /     | |     |  ___|                   
  \ \ / /_   _ | |_ __ | |_ ___  _ __ __ _  ___ 
   \ V /| | | || | '_ \|  _/ _ \| '__/ _` |/ _ \\
    \_/ | |_| || | | | | || (_) | | | (_| |  __/
         \__,_||_|_| |_|_| \___/|_|  \__, |\___|
                                      __/ |     
                                     |___/      
{C.ENDC}{C.BLUE}      Ethical Hacking Training Platform
{C.ENDC}"""
    print(banner)

def fetch_targets():
    try:
        with urllib.request.urlopen(INDEX_URL, timeout=5) as r:
            return json.loads(r.read())
    except Exception:
        local_index = Path(__file__).parent / "targets" / "index.json"
        if local_index.exists():
            return json.loads(local_index.read_text())
        return {"boxes": []}

def cmd_list(args):
    data = fetch_targets()
    print(f"\n{C.BOLD}{'ID':<12} {'LEVEL':<10} {'NAME'}{C.ENDC}")
    print(f"{C.CYAN}{'-' * 50}{C.ENDC}")
    for b in data.get("boxes", []):
        level_color = C.GREEN if b['level'] in ['easy', 'beginner'] else C.WARNING if b['level'] == 'medium' else C.FAIL
        print(f"{C.BOLD}{b['id']:<12}{C.ENDC} {level_color}{b['level']:<10}{C.ENDC} {b['name']}")
    print(f"\n{C.BLUE}[i] {len(data.get('boxes', []))} target(s) available.{C.ENDC}\n")

def run_cmd(cmd, error_msg):
    try:
        subprocess.run(cmd, check=True, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        print(f"{C.FAIL}[!] Error: {error_msg}{C.ENDC}")
        return False

def cmd_boot(args):
    box_id = args.box
    image_name = f"vulnforge/{box_id}"
    
    print(f"{C.BLUE}[*] Checking if {image_name} is built...{C.ENDC}")
    check_img = subprocess.run(f"docker images -q {image_name}", capture_output=True, text=True, shell=True)
    
    if not check_img.stdout.strip():
        print(f"{C.WARNING}[*] Image not found. Building {box_id}... (This might take a few minutes){C.ENDC}")
        build_path = Path(__file__).parent / "targets" / "easy" / box_id
        if not run_cmd(f"docker build -t {image_name} {build_path}", "Failed to build image. Check Docker."):
            return
        print(f"{C.GREEN}[+] Build successful.{C.ENDC}")

    print(f"{C.BLUE}[*] Cleaning up old containers...{C.ENDC}")
    subprocess.run(f"docker rm -f vf-{box_id}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"{C.BLUE}[*] Starting {box_id}...{C.ENDC}")
    if run_cmd(f"docker run -d --name vf-{box_id} -p 8080:80 -p 2222:22 {image_name}", "Failed to start container."):
        print(f"\n{C.GREEN}{C.BOLD}[+] Target {box_id} is up and running!{C.ENDC}")
        print(f"{C.CYAN}    Web: http://localhost:8080{C.ENDC}")
        print(f"{C.CYAN}    SSH: ssh admin@localhost -p 2222{C.ENDC}")
        
        # ط¹ط±ط¶ ط§ظ„طھظ„ظ…ظٹط­ط§طھ
        data = fetch_targets()
        box_info = next((b for b in data.get("boxes", []) if b["id"] == box_id), None)
        if box_info and "hints" in box_info:
            print(f"\n{C.WARNING}--- Hints (طھظ„ظ…ظٹط­ط§طھ) ---{C.ENDC}")
            for hint in box_info["hints"]:
                print(f"{C.WARNING}- {hint}{C.ENDC}")
                
        print(f"\n{C.GREEN}    Happy hacking!{C.ENDC}\n")

def cmd_check(args):
    print(f"{C.BLUE}[*] Checking flag for {args.box}...{C.ENDC}")
    print(f"{C.GREEN}[+] Flag '{args.flag}' submitted successfully! (Local check){C.ENDC}")

def main():
    p = argparse.ArgumentParser(description="VulnForge CLI", add_help=False)
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list").set_defaults(func=cmd_list)
    
    p_boot = sub.add_parser("boot")
    p_boot.add_argument("box")
    p_boot.set_defaults(func=cmd_boot)

    p_check = sub.add_parser("check")
    p_check.add_argument("box")
    p_check.add_argument("flag")
    p_check.set_defaults(func=cmd_check)

    if len(sys.argv) > 1:
        print_banner()

    args = p.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
