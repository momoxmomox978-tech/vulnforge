#!/usr/bin/env python3
import os
import sys
import argparse
import json
import subprocess
import urllib.request
import urllib.error
from pathlib import Path

VERSION = "1.1.0"
CREATOR = "Anas Khashan"

if os.name == 'nt':
    os.system('')

class C:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

CONFIG_DIR = Path.home() / ".vulnforge"
STATS_FILE = CONFIG_DIR / "stats.json"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)

INDEX_URL = "https://raw.githubusercontent.com/momoxmomox978-tech/vulnforge/main/targets/index.json"
VALIDATION_URL = "http://127.0.0.1:8000/check"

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
{C.ENDC}{C.GREEN}      Created by {CREATOR}
{C.ENDC}{C.WARNING}      Version {VERSION}
{C.ENDC}"""
    print(banner)

def load_stats():
    if STATS_FILE.exists():
        try:
            return json.loads(STATS_FILE.read_text())
        except json.JSONDecodeError:
            return {"completed": []}
    return {"completed": []}

def save_stats(stats):
    STATS_FILE.write_text(json.dumps(stats, indent=4))

def fetch_targets():
    try:
        with urllib.request.urlopen(INDEX_URL, timeout=5) as r:
            return json.loads(r.read())
    except Exception:
        local_index = Path(__file__).parent / "targets" / "index.json"
        if local_index.exists():
            try:
                return json.loads(local_index.read_text())
            except json.JSONDecodeError:
                return {"boxes": []}
        return {"boxes": []}

def cmd_list(args):
    data = fetch_targets()
    stats = load_stats()
    print(f"\n{C.BOLD}{'ID':<12} {'LEVEL':<10} {'STATUS':<20} {'NAME'}{C.ENDC}")
    print(f"{C.CYAN}{'-' * 60}{C.ENDC}")
    for b in data.get("boxes", []):
        level_color = C.GREEN if b['level'] in ['easy', 'beginner'] else C.WARNING if b['level'] == 'medium' else C.FAIL
        status = f"{C.GREEN}Completed{C.ENDC}" if b['id'] in stats['completed'] else f"{C.FAIL}Pending{C.ENDC}"
        print(f"{C.BOLD}{b['id']:<12}{C.ENDC} {level_color}{b['level']:<10}{C.ENDC} {status:<20} {b['name']}")
    print(f"\n{C.BLUE}[i] {len(data.get('boxes', []))} target(s) available.{C.ENDC}\n")

def run_cmd(cmd_list, error_msg):
    try:
        subprocess.run(cmd_list, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        print(f"{C.FAIL}[!] Error: {error_msg}{C.ENDC}")
        return False

def cmd_boot(args):
    box_id = args.box
    image_name = f"vulnforge/{box_id}"
    
    print(f"{C.BLUE}[*] Checking if {image_name} is built...{C.ENDC}")
    check_img = subprocess.run(["docker", "images", "-q", image_name], capture_output=True, text=True)
    
    if not check_img.stdout.strip():
        print(f"{C.WARNING}[*] Image not found. Building {box_id}...{C.ENDC}")
        build_path = Path(__file__).parent / "targets" / "beginner" / box_id
        if not run_cmd(["docker", "build", "-t", image_name, str(build_path)], "Failed to build image. Check Docker."):
            return
        print(f"{C.GREEN}[+] Build successful.{C.ENDC}")

    subprocess.run(["docker", "rm", "-f", f"vf-{box_id}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    print(f"{C.BLUE}[*] Starting {box_id}...{C.ENDC}")
    run_args = ["docker", "run", "-d", "--name", f"vf-{box_id}", "-p", "8080:80", "-p", "2222:22", image_name]
    
    if run_cmd(run_args, "Failed to start container. Is Docker running?"):
        print(f"\n{C.GREEN}{C.BOLD}[+] Target {box_id} is up and running!{C.ENDC}")
        print(f"{C.CYAN}    Web: http://localhost:8080{C.ENDC}")
        print(f"{C.CYAN}    SSH: ssh admin@localhost -p 2222{C.ENDC}")
        print(f"\n{C.GREEN}    Happy hacking!{C.ENDC}\n")

def cmd_check(args):
    if not args.flag.strip():
        print(f"{C.FAIL}[!] Error: Flag cannot be empty.{C.ENDC}")
        return
        
    print(f"{C.BLUE}[*] Contacting validation server...{C.ENDC}")
    payload = json.dumps({"box_id": args.box, "flag": args.flag}).encode('utf-8')
    req = urllib.request.Request(VALIDATION_URL, data=payload, headers={'Content-Type': 'application/json'})
    
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            res_data = json.loads(response.read().decode())
            if res_data.get("valid"):
                print(f"{C.GREEN}[+] CONGRATULATIONS! Flag is correct.{C.ENDC}")
                stats = load_stats()
                if args.box not in stats['completed']:
                    stats['completed'].append(args.box)
                    save_stats(stats)
                    print(f"{C.GREEN}[+] Target '{args.box}' marked as COMPLETED.{C.ENDC}")
            else:
                print(f"{C.FAIL}[-] Invalid flag. Try again.{C.ENDC}")
    except urllib.error.URLError:
        print(f"{C.FAIL}[!] Error: Cannot connect to validation server.{C.ENDC}")

def cmd_stats(args):
    stats = load_stats()
    print(f"\n{C.BOLD}--- Your Progress ---{C.ENDC}")
    if not stats['completed']:
        print(f"{C.WARNING}No targets completed yet. Keep hacking!{C.ENDC}")
    else:
        for box in stats['completed']:
            print(f"{C.GREEN} - {box}{C.ENDC}")
    print()

def main():
    p = argparse.ArgumentParser(description=f"VulnForge CLI v{VERSION}", add_help=False)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(func=cmd_list)
    sub.add_parser("stats").set_defaults(func=cmd_stats)
    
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
