#!/usr/bin/env python3
"""CronMon — Simple heartbeat & uptime monitor for cron jobs. Author: HamdenTwins Digital. MIT. v1.0.0"""
import sys, os, json, time, argparse, urllib.request
from pathlib import Path
V="1.0.0"

def cmd_heartbeat(args):
    """Send heartbeat ping."""
    url = args.url or os.environ.get("CRONMON_URL")
    if not url:
        print("Set CRONMON_URL or use --url"); sys.exit(1)
    try:
        urllib.request.urlopen(urllib.request.Request(url, method="POST" if args.post else "GET"), timeout=10)
        print(f"✅ Heartbeat sent to {url}")
    except Exception as e: print(f"❌ Failed: {e}"); sys.exit(1)

def cmd_wrap(args):
    """Wrap a command with heartbeat on success/failure."""
    import subprocess
    url = args.url or os.environ.get("CRONMON_URL")
    cmd = " ".join(args.command)
    print(f"Running: {cmd}")
    start = time.time()
    result = subprocess.run(args.command, capture_output=True, text=True)
    elapsed = time.time() - start
    status = "success" if result.returncode == 0 else "failure"
    if url:
        try:
            ping_url = f"{url}?status={status}&duration={int(elapsed)}"
            urllib.request.urlopen(ping_url, timeout=10)
        except: pass
    print(f"{'✅' if result.returncode==0 else '❌'} {status} ({elapsed:.1f}s)")
    sys.exit(result.returncode)

def cmd_log(args):
    """Log heartbeat to file."""
    logfile = Path(args.file or os.path.expanduser("~/.cronmon.log"))
    entry = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "job": args.job or "unknown", "status": "ok"}
    with open(logfile, "a") as f: f.write(json.dumps(entry)+"\n")
    print(f"Logged: {logfile}")

def cmd_check(args):
    """Check recent heartbeats."""
    logfile = Path(args.file or os.path.expanduser("~/.cronmon.log"))
    if not logfile.exists(): print("No log file"); return
    entries = [json.loads(l) for l in logfile.read_text().strip().split("\n") if l]
    recent = entries[-10:]
    for e in recent: print(f"  {e['time']}  {e.get('job','?'):20s}  {e.get('status','?')}")

def main():
    p = argparse.ArgumentParser(description=f"CronMon v{V}")
    s = p.add_subparsers(dest="cmd")
    hb = s.add_parser("heartbeat"); hb.add_argument("--url"); hb.add_argument("--post",action="store_true"); hb.set_defaults(func=cmd_heartbeat)
    wr = s.add_parser("wrap"); wr.add_argument("--url"); wr.add_argument("command",nargs="+"); wr.set_defaults(func=cmd_wrap)
    lg = s.add_parser("log"); lg.add_argument("--file"); lg.add_argument("--job"); lg.set_defaults(func=cmd_log)
    ck = s.add_parser("check"); ck.add_argument("--file"); ck.set_defaults(func=cmd_check)
    a = p.parse_args()
    if not a.cmd: p.print_help(); return
    a.func(a)

if __name__=="__main__": main()
