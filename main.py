#!/usr/bin/env python3
# main.py — entry point for the SDN Packet Logger; run this file to start the server

from http.server import HTTPServer
from server import Handler

PORT = 8080

if __name__ == "__main__":
    print(f"\n  SDN Packet Logger | Open: http://localhost:{PORT}  (Ctrl+C to stop)\n")
    try:
        HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
