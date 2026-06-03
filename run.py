#!/usr/bin/env python3
"""
VeritasAI Web Server Runner
"""
import sys
from backend.server import run_server

def main():
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"[WARNING] Invalid port parameter. Defaulting to {port}.")
            
    run_server(port)

if __name__ == "__main__":
    main()
