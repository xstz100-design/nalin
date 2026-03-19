#!/usr/bin/env python3
"""
一键启动 WhatsApp + Nalin + OpenClaw 完整系统
Start complete WhatsApp system with single command

Usage:
  python start_all.py                    # Personal mode
  python start_all.py --work             # Work mode
  python start_all.py --account my_acc   # Custom account name
"""

import subprocess
import time
import sys
import argparse
import signal
import os
from pathlib import Path

# Color codes for terminal output
class Colors:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    GRAY = '\033[90m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text, color=Colors.CYAN):
    """Print colored header"""
    print(f"\n{color}{text}{Colors.END}")

def print_step(num, text):
    """Print step indicator"""
    print(f"{Colors.CYAN}[{num}/3]{Colors.END} {text}")

def print_status(text, status="OK", color=Colors.GREEN):
    """Print status message"""
    symbol = "✓" if status == "OK" else "✗" if status == "ERROR" else "⚠"
    print(f"      {color}{symbol}{Colors.END} {text}")

class SystemController:
    """Control WhatsApp system startup/shutdown"""
    
    def __init__(self, account_id, port):
        self.account_id = account_id
        self.port = port
        self.processes = []
        self.base_dir = Path(__file__).parent
        
    def show_banner(self):
        """Show startup banner"""
        print_header("╔════════════════════════════════════════╗")
        print_header("║  WhatsApp + Nalin Complete System      ║")
        print_header("║  一键启动系统                          ║")
        print_header("╚════════════════════════════════════════╝")
        print(f"\n  Account: {Colors.YELLOW}{self.account_id}{Colors.END} on port {Colors.YELLOW}{self.port}{Colors.END}")
        print()
    
    def start_nalin(self):
        """Start Nalin API service"""
        print_step(1, "Starting Nalin API...")
        try:
            # Start Nalin in background
            proc = subprocess.Popen(
                [sys.executable, "-m", "aworld.examples.nalin_chatbot.nalin_api_server"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=str(self.base_dir)
            )
            self.processes.append(("Nalin", proc))
            print_status(f"Nalin started (PID: {proc.pid})")
            time.sleep(2)  # Wait for Nalin to fully start
            return True
        except Exception as e:
            print_status(f"Failed to start Nalin: {e}", "ERROR", Colors.RED)
            return False
    
    def start_openclaw(self):
        """Start OpenClaw service"""
        print_step(2, "Starting OpenClaw...")
        try:
            script_path = self.base_dir / "start_openclaw_personal.ps1"
            
            # Try to start PowerShell script
            if os.name == 'nt':  # Windows
                proc = subprocess.Popen(
                    ["powershell.exe", "-NoProfile", "-File", str(script_path)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    cwd=str(self.base_dir)
                )
                self.processes.append(("OpenClaw", proc))
                print_status(f"OpenClaw started (PID: {proc.pid})")
            else:
                print_status("OpenClaw (Windows only, skipping)", "WARNING", Colors.YELLOW)
            
            time.sleep(2)
            return True
        except Exception as e:
            print_status(f"OpenClaw may not be available: {e}", "WARNING", Colors.YELLOW)
            return False
    
    def start_agent(self):
        """Start WhatsApp agent (foreground)"""
        print_step(3, "Starting WhatsApp Agent...")
        print()
        print("═" * 40)
        print(f"{Colors.GREEN}System Ready - Processing Messages{Colors.END}")
        print("═" * 40)
        print(f"\n{Colors.YELLOW}Press Ctrl+C to stop all services{Colors.END}\n")
        
        try:
            subprocess.run(
                [sys.executable, "whatsapp_nalin_openclaw.py", self.account_id, str(self.port)],
                cwd=str(self.base_dir),
                check=False
            )
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}Received shutdown signal...{Colors.END}")
    
    def shutdown(self):
        """Shutdown all processes"""
        print()
        print_header("Stopping all services...")
        for name, proc in self.processes:
            try:
                proc.terminate()
                proc.wait(timeout=3)
                print_status(f"{name} stopped")
            except Exception as e:
                try:
                    proc.kill()
                    print_status(f"{name} killed")
                except:
                    pass
        print_header(f"{Colors.GREEN}System stopped{Colors.END}")
    
    def run(self):
        """Run complete system"""
        self.show_banner()
        
        # Register signal handler
        def signal_handler(sig, frame):
            self.shutdown()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        
        # Start services
        if not self.start_nalin():
            print(f"{Colors.RED}Nalin is required. Exiting.{Colors.END}")
            return
        
        self.start_openclaw()
        self.start_agent()
        self.shutdown()

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Start WhatsApp + Nalin + OpenClaw complete system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python start_all.py                    # Default (account_1, port 18789)
  python start_all.py --account my_acc   # Custom account
  python start_all.py --port 18790       # Custom port
        """
    )
    
    parser.add_argument("--account", default="account_1", help="Account name (default: account_1)")
    parser.add_argument("--port", type=int, default=18789, help="OpenClaw port (default: 18789)")
    
    args = parser.parse_args()
    
    controller = SystemController(args.account, args.port)
    controller.run()

if __name__ == "__main__":
    main()
