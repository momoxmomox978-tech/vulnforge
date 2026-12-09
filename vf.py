#!/usr/bin/env python3
import os
import sys
import argparse
import json
import subprocess
import urllib.request
import urllib.error
import shutil
from pathlib import Path

VERSION = "1.2.0"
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
   \ V /| | | || | '_ \|  _/ _ \| '__/ _` |/ _ \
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
            data = json.loads(STATS_FILE.read_text(encoding="utf-8"))
            return {"completed": data.get("completed", [])}
        except json.JSONDecodeError:
            return {"completed": []}
    return {"completed": []}

def save_stats(stats):
    STATS_FILE.write_text(json.dumps(stats, indent=4), encoding="utf-8")

def fetch_targets(local_only=False):
    local_index = Path(__file__).parent / "targets" / "index.json"
    
    if local_only and local_index.exists():
        return json.loads(local_index.read_text(encoding="utf-8"))
        
    try:
        with urllib.request.urlopen(INDEX_URL, timeout=5) as r:
            return json.loads(r.read())
    except Exception:
        if local_index.exists():
            return json.loads(local_index.read_text(encoding="utf-8"))
        return {"boxes": []}

def cmd_list(args):
    data = fetch_targets(args.local)
    stats = load_stats()
    print(f"\n{C.BOLD}{'ID':<12} {'LEVEL':<10} {'STATUS':<15} {'NAME'}{C.ENDC}")
    print(f"{C.CYAN}{'-' * 60}{C.ENDC}")
    for b in data.get("boxes", []):
        level_color = C.GREEN if b['level'] in ['easy', 'beginner'] else C.WARNING if b['level'] == 'medium' else C.FAIL
        
        is_completed = b['id'] in stats['completed']
        status_text = "Completed" if is_completed else "Pending"
        status_color = C.GREEN if is_completed else C.FAIL
        
        # Fix ANSI alignment
        print(f"{C.BOLD}{b['id']:<12}{C.ENDC} {level_color}{b['level']:<10}{C.ENDC} {status_color}{status_text:<15}{C.ENDC} {b['name']}")
    print(f"\n{C.BLUE}[i] {len(data.get('boxes', []))} target(s) available.{C.ENDC}\n")

def check_docker():
    if not shutil.which("docker"):
        print(f"{C.FAIL}[!] Error: Docker is not installed or not found in PATH.{C.ENDC}")
        return False
    return True

def run_cmd(cmd_list):
    try:
        subprocess.run(cmd_list, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        return True, ""
    except subprocess.CalledProcessError as e:
        return False, e.stderr
    except FileNotFoundError:
        return False, "Docker executable not found."

def cmd_boot(args):
    if not check_docker(): return
    
    data = fetch_targets(args.local)
    box_info = next((b for b in data.get("boxes", []) if b["id"] == args.box), None)
    
    if not box_info:
        print(f"{C.FAIL}[!] Error: Target '{args.box}' not found in index.{C.ENDC}")
        return

    image_name = f"vulnforge/{args.box}"
    
    # Check image
    check_img = subprocess.run(["docker", "images", "-q", image_name], capture_output=True, text=True)
    if not check_img.stdout.strip() or args.rebuild:
        print(f"{C.WARNING}[*] Building {args.box}...{C.ENDC}")
        build_path = Path(__file__).parent / "targets" / box_info["level"] / args.box
        if not build_path.exists():
             print(f"{C.FAIL}[!] Error: Source directory not found at {build_path}{C.ENDC}")
             return
        success, err = run_cmd(["docker", "build", "-t", image_name, str(build_path)])
        if not success:
            print(f"{C.FAIL}[!] Build failed:\n{err}{C.ENDC}")
            return
        print(f"{C.GREEN}[+] Build successful.{C.ENDC}")

    # Clean old
    subprocess.run(["docker", "rm", "-f", f"vf-{args.box}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Start new
    web_port = args.web_port or box_info.get("web_port", 8080)
    ssh_port = args.ssh_port or box_info.get("ssh_port", 2222)
    
    print(f"{C.BLUE}[*] Starting {args.box} on Web:{web_port}, SSH:{ssh_port}...{C.ENDC}")
    run_args = ["docker", "run", "-d", "--name", f"vf-{args.box}", "-p", f"{web_port}:80", "-p", f"{ssh_port}:22", image_name]
    
    success, err = run_cmd(run_args)
    if not success:
        print(f"{C.FAIL}[!] Failed to start container:\n{err}{C.ENDC}")
        return
        
    print(f"\n{C.GREEN}{C.BOLD}[+] Target {args.box} is up and running!{C.ENDC}")
    print(f"{C.CYAN}    Web: http://localhost:{web_port}{C.ENDC}")
    print(f"{C.CYAN}    SSH: ssh admin@localhost -p {ssh_port}{C.ENDC}")
    
    if "hints" in box_info:
        print(f"\n{C.WARNING}--- HINTS ---{C.ENDC}")
        for hint in box_info["hints"]:
            print(f"{C.WARNING}- {hint}{C.ENDC}")
            
    print(f"\n{C.GREEN}    Happy hacking!{C.ENDC}\n")

def cmd_stop(args):
    if not check_docker(): return
    print(f"{C.BLUE}[*] Stopping {args.box}...{C.ENDC}")
    subprocess.run(["docker", "rm", "-f", f"vf-{args.box}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"{C.GREEN}[+] Stopped.{C.ENDC}")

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
                print(f"{C.GREEN}[+] CONGRATULATIONS! Flag is correct. ({res_data.get('solved', 1)}/{res_data.get('total', 1)}){C.ENDC}")
                stats = load_stats()
                
                # Simulate progress tracking (simple version)
                if args.box not in stats['completed']:
                    # In a full version, you'd track individual flags.
                    # Here we just mark complete if they get the 3rd flag.
                    stats['completed'].append(args.box)
                    save_stats(stats)
                    print(f"{C.GREEN}[+] Target '{args.box}' marked as COMPLETED.{C.ENDC}")
            else:
                print(f"{C.FAIL}[-] Invalid flag. Try again.{C.ENDC}")
    except urllib.error.HTTPError as e:
        print(f"{C.FAIL}[!] Server Error: {e.code} {e.reason}{C.ENDC}")
    except urllib.error.URLError:
        print(f"{C.FAIL}[!] Cannot connect to validation server. Is it running?{C.ENDC}")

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
    p = argparse.ArgumentParser(description=f"VulnForge CLI v{VERSION}")
    p.add_argument("--local", action="store_true", help="Use local index.json instead of fetching from GitHub")
    sub = p.add_subparsers(dest="cmd", required=True)

    # List
    sub.add_parser("list").set_defaults(func=cmd_list)
    
    # Boot
    p_boot = sub.add_parser("boot")
    p_boot.add_argument("box")
    p_boot.add_argument("--rebuild", action="store_true", help="Force rebuild the image")
    p_boot.add_argument("--web-port", type=int, help="Custom web port")
    p_boot.add_argument("--ssh-port", type=int, help="Custom SSH port")
    p_boot.set_defaults(func=cmd_boot)

    # Stop
    p_stop = sub.add_parser("stop")
    p_stop.add_argument("box")
    p_stop.set_defaults(func=cmd_stop)

    # Check
    p_check = sub.add_parser("check")
    p_check.add_argument("box")
    p_check.add_argument("flag")
    p_check.set_defaults(func=cmd_check)

    # Stats
    sub.add_parser("stats").set_defaults(func=cmd_stats)

    if len(sys.argv) > 1 and sys.argv[1] not in ['-h', '--help']:
        print_banner()

    args = p.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()