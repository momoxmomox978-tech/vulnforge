#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

VERSION = "1.2.1"
CREATOR = "Anas Khashan"
BOX_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")

class C:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    WARNING = "\033[93m"
    FAIL = "\033[91m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"


CONFIG_DIR = Path.home() / ".vulnforge"
STATS_FILE = CONFIG_DIR / "stats.json"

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
    """Load per-target solved flag indexes; tolerate old or damaged stats files."""
    if not STATS_FILE.exists():
        return {"flags_solved": {}}
    try:
        data = json.loads(STATS_FILE.read_text(encoding="utf-8"))
        solved = data.get("flags_solved", {}) if isinstance(data, dict) else {}
        if not isinstance(solved, dict):
            solved = {}
        clean = {}
        for box_id, indexes in solved.items():
            if isinstance(box_id, str) and isinstance(indexes, list):
                clean[box_id] = sorted({
                    value for value in indexes
                    if isinstance(value, int) and not isinstance(value, bool) and value >= 0
                })
        return {"flags_solved": clean}
    except (OSError, UnicodeError, json.JSONDecodeError):
        backup = STATS_FILE.with_suffix(".json.corrupt")
        try:
            if not backup.exists():
                shutil.copy2(STATS_FILE, backup)
        except OSError:
            pass
        return {"flags_solved": {}}


def save_stats(stats):
    """Write stats atomically to avoid corrupting progress on interruption."""
    fd, temp_name = tempfile.mkstemp(prefix="stats-", suffix=".tmp", dir=str(CONFIG_DIR))
    try:
        try:
            stream = os.fdopen(fd, "w", encoding="utf-8")
        except OSError:
            os.close(fd)
            raise
        with stream:
            json.dump(stats, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, STATS_FILE)
    finally:
        try:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
        except OSError:
            pass


def fetch_targets(local_only=False):
    local_index = Path(__file__).parent / "targets" / "index.json"
    if local_only and local_index.is_file():
        try:
            data = json.loads(local_index.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {"boxes": []}
        except (OSError, UnicodeError, json.JSONDecodeError):
            print(f"{C.FAIL}[!] Local target index is invalid.{C.ENDC}")
            return {"boxes": []}

    try:
        with urllib.request.urlopen(INDEX_URL, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
            if not isinstance(data, dict) or not isinstance(data.get("boxes"), list):
                raise ValueError("Unexpected target index format")
            return data
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError):
        if local_index.is_file():
            try:
                data = json.loads(local_index.read_text(encoding="utf-8"))
                if isinstance(data, dict) and isinstance(data.get("boxes"), list):
                    print(f"{C.WARNING}[!] Online index unavailable; using local index.{C.ENDC}")
                    return data
            except (OSError, UnicodeError, json.JSONDecodeError):
                pass
        print(f"{C.FAIL}[!] Could not load target index.{C.ENDC}")
        return {"boxes": []}


def valid_box_id(box_id):
    return isinstance(box_id, str) and bool(BOX_ID_RE.fullmatch(box_id))


def valid_port(port):
    return isinstance(port, int) and not isinstance(port, bool) and 1 <= port <= 65535


def cmd_list(args):
    data = fetch_targets(args.local)
    stats = load_stats()
    print(f"\n{C.BOLD}{'ID':<12} {'LEVEL':<10} {'STATUS':<15} {'NAME'}{C.ENDC}")
    print(f"{C.CYAN}{'-' * 60}{C.ENDC}")
    for box in data.get("boxes", []):
        if not isinstance(box, dict) or not valid_box_id(box.get("id")):
            continue
        level = str(box.get("level", "unknown"))
        level_color = C.GREEN if level in ["easy", "beginner"] else C.WARNING if level == "medium" else C.FAIL
        solved = stats["flags_solved"].get(box["id"], [])
        total = box.get("flag_count", box.get("flags_total"))
        completed = isinstance(total, int) and not isinstance(total, bool) and total > 0 and len(solved) >= total
        status = "Completed" if completed else f"{len(solved)} solved"
        status_color = C.GREEN if completed else C.WARNING
        print(f"{C.BOLD}{box['id']:<12}{C.ENDC} {level_color}{level:<10}{C.ENDC} {status_color}{status:<15}{C.ENDC} {box.get('name', 'Unnamed target')}")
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
    except subprocess.CalledProcessError as exc:
        return False, exc.stderr or str(exc)
    except FileNotFoundError:
        return False, "Docker executable not found."


def cmd_boot(args):
    if not check_docker():
        return
    data = fetch_targets(args.local)
    box_info = next((box for box in data.get("boxes", []) if isinstance(box, dict) and box.get("id") == args.box), None)
    if not box_info or not valid_box_id(args.box):
        print(f"{C.FAIL}[!] Error: Invalid or unknown target '{args.box}'.{C.ENDC}")
        return

    web_port = args.web_port if args.web_port is not None else box_info.get("web_port", 8080)
    ssh_port = args.ssh_port if args.ssh_port is not None else box_info.get("ssh_port", 2222)
    if not valid_port(web_port) or not valid_port(ssh_port) or web_port == ssh_port:
        print(f"{C.FAIL}[!] Error: Ports must be different integers between 1 and 65535.{C.ENDC}")
        return

    image_name = f"vulnforge/{args.box}"
    check_img = subprocess.run(["docker", "images", "-q", image_name], capture_output=True, text=True)
    if not check_img.stdout.strip() or args.rebuild:
        print(f"{C.WARNING}[*] Building {args.box}...{C.ENDC}")
        level = box_info.get("level", "")
        if not isinstance(level, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,31}", level):
            print(f"{C.FAIL}[!] Error: Target index contains an invalid level.{C.ENDC}")
            return
        targets_root = (Path(__file__).parent / "targets").resolve()
        build_path = (targets_root / level / args.box).resolve()
        if targets_root not in build_path.parents or not build_path.is_dir():
            print(f"{C.FAIL}[!] Error: Source directory not found at {build_path}{C.ENDC}")
            return
        success, error = run_cmd(["docker", "build", "-t", image_name, str(build_path)])
        if not success:
            print(f"{C.FAIL}[!] Build failed:\n{error}{C.ENDC}")
            return
        print(f"{C.GREEN}[+] Build successful.{C.ENDC}")

    subprocess.run(["docker", "rm", "-f", f"vf-{args.box}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"{C.BLUE}[*] Starting {args.box} on Web:{web_port}, SSH:{ssh_port}...{C.ENDC}")

    # Bind intentionally vulnerable training services to loopback only.
    run_args = [
        "docker", "run", "-d", "--name", f"vf-{args.box}",
        "-p", f"127.0.0.1:{web_port}:80",
        "-p", f"127.0.0.1:{ssh_port}:22",
        image_name,
    ]
    success, error = run_cmd(run_args)
    if not success:
        print(f"{C.FAIL}[!] Failed to start container:\n{error}{C.ENDC}")
        return

    print(f"\n{C.GREEN}{C.BOLD}[+] Target {args.box} is running locally.{C.ENDC}")
    print(f"{C.CYAN}    Web: http://127.0.0.1:{web_port}{C.ENDC}")
    print(f"{C.CYAN}    SSH: ssh admin@127.0.0.1 -p {ssh_port}{C.ENDC}")
    if isinstance(box_info.get("hints"), list):
        print(f"\n{C.WARNING}--- HINTS ---{C.ENDC}")
        for hint in box_info["hints"]:
            print(f"{C.WARNING}- {hint}{C.ENDC}")
    print(f"\n{C.GREEN}    Happy hacking!{C.ENDC}\n")


def cmd_stop(args):
    if not check_docker():
        return
    if not valid_box_id(args.box):
        print(f"{C.FAIL}[!] Error: Invalid target ID.{C.ENDC}")
        return
    print(f"{C.BLUE}[*] Stopping {args.box}...{C.ENDC}")
    result = subprocess.run(["docker", "rm", "-f", f"vf-{args.box}"], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"{C.GREEN}[+] Stopped.{C.ENDC}")
    else:
        print(f"{C.WARNING}[i] Target was not running or could not be removed.{C.ENDC}")


def cmd_check(args):
    if not valid_box_id(args.box):
        print(f"{C.FAIL}[!] Error: Invalid target ID.{C.ENDC}")
        return
    flag = args.flag.strip()
    if not flag:
        print(f"{C.FAIL}[!] Error: Flag cannot be empty.{C.ENDC}")
        return

    print(f"{C.BLUE}[*] Contacting validation server...{C.ENDC}")
    payload = json.dumps({"box_id": args.box, "flag": flag}).encode("utf-8")
    request = urllib.request.Request(
        VALIDATION_URL, data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            result = json.loads(response.read().decode("utf-8"))
        if not isinstance(result, dict):
            print(f"{C.FAIL}[!] Server returned an invalid response.{C.ENDC}")
            return
        if result.get("valid"):
            index = result.get("flag_index")
            total = result.get("total")
            if (not isinstance(index, int) or isinstance(index, bool)
                    or not isinstance(total, int) or isinstance(total, bool)
                    or not (0 <= index < total)):
                print(f"{C.FAIL}[!] Server returned an invalid progress response.{C.ENDC}")
                return
            stats = load_stats()
            solved = set(stats["flags_solved"].get(args.box, []))
            is_new = index not in solved
            solved.add(index)
            stats["flags_solved"][args.box] = sorted(solved)
            try:
                save_stats(stats)
            except OSError as exc:
                print(f"{C.FAIL}[!] Could not save progress: {exc}.{C.ENDC}")
                return
            print(f"{C.GREEN}[+] Correct flag! Progress: {len(solved)}/{total}.{C.ENDC}")
            if len(solved) >= total:
                print(f"{C.GREEN}{C.BOLD}[+] Target '{args.box}' COMPLETED!{C.ENDC}")
            elif is_new:
                print(f"{C.CYAN}[i] Progress saved. Find the remaining flags.{C.ENDC}")
            else:
                print(f"{C.WARNING}[i] This flag was already recorded.{C.ENDC}")
        else:
            print(f"{C.FAIL}[-] Invalid flag. Try again.{C.ENDC}")
    except urllib.error.HTTPError as exc:
        print(f"{C.FAIL}[!] Server Error: HTTP {exc.code}.{C.ENDC}")
    except urllib.error.URLError:
        print(f"{C.FAIL}[!] Cannot connect to validation server at {VALIDATION_URL}.{C.ENDC}")
    except (TimeoutError, json.JSONDecodeError, UnicodeError):
        print(f"{C.FAIL}[!] The validation server timed out or returned invalid JSON.{C.ENDC}")
    except OSError:
        print(f"{C.FAIL}[!] Cannot connect to validation server at {VALIDATION_URL}.{C.ENDC}")


def cmd_stats(args):
    stats = load_stats()
    print(f"\n{C.BOLD}--- Your Progress ---{C.ENDC}")
    if not stats["flags_solved"]:
        print(f"{C.WARNING}No flags recorded yet. Keep learning!{C.ENDC}")
    else:
        for box_id, indexes in sorted(stats["flags_solved"].items()):
            print(f"{C.GREEN} - {box_id}: {len(indexes)} flag(s) solved{C.ENDC}")
    print()


def main():
    parser = argparse.ArgumentParser(description=f"VulnForge CLI v{VERSION}")
    parser.add_argument("--local", action="store_true", help="Use local index.json instead of fetching from GitHub")
    subparsers = parser.add_subparsers(dest="cmd", required=True)

    subparsers.add_parser("list").set_defaults(func=cmd_list)

    boot = subparsers.add_parser("boot")
    boot.add_argument("box")
    boot.add_argument("--rebuild", action="store_true", help="Force rebuild the image")
    boot.add_argument("--web-port", type=int, help="Custom local web port")
    boot.add_argument("--ssh-port", type=int, help="Custom local SSH port")
    boot.set_defaults(func=cmd_boot)

    stop = subparsers.add_parser("stop")
    stop.add_argument("box")
    stop.set_defaults(func=cmd_stop)

    check = subparsers.add_parser("check")
    check.add_argument("box")
    check.add_argument("flag")
    check.set_defaults(func=cmd_check)

    subparsers.add_parser("stats").set_defaults(func=cmd_stats)

    if len(sys.argv) > 1 and sys.argv[1] not in ["-h", "--help"]:
        print_banner()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
