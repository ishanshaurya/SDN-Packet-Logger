# SDN Packet Logger

**PES2UG24CS464 — Shaurya Ishan | Project 5**

---

## What this project does

This project simulates a Software Defined Networking (SDN) environment where network packets are captured, logged, and acted on by a controller. It runs entirely in Python with no external dependencies, and you view the output through a web browser.

In a real SDN network, a central controller decides what happens to each packet — forward it, drop it, or redirect it to another port. This project simulates that behaviour and shows you the decisions in real time.

---

## How it works

When you run the project, a local web server starts on port 8080. A background thread continuously generates fake network packets and simulates SDN controller decisions. The browser fetches this data every 800 milliseconds and updates two tables live.

```
main.py  →  starts the HTTP server
server.py  →  handles /start, /stop, /data, /clear
simulator.py  →  background thread, generates packets and SDN decisions
packet_log[ ] and controller_events[ ]  →  shared lists in memory
index.html  →  polls /data every 800ms, renders tables
```

---

## Project structure

```
sdn_packet_logger/
├── main.py            # Entry point — starts the server on port 8080
├── server.py          # HTTP request handler, routes, JSON serialisation
├── simulator.py       # Packet generator and SDN controller logic
├── static/
│   └── index.html     # Frontend — architecture explainer + live logger
└── output/            # Put your screenshots here
```

---

## How to run

**Requirements:** Python 3 only. No pip installs needed.

```bash
cd sdn_packet_logger
python3 main.py
```

Then open your browser and go to:

```
http://localhost:8080
```

---

## What you see in the browser

**How it works tab** — a diagram of the system architecture, component cards you can click for explanations, a 5-step flow walkthrough, and a built-in demo simulation you can start and stop.

**Live Logger tab** — two live tables side by side:

- Left table: packet headers (source IP, destination IP, protocol, size, TTL, flags)
- Right table: SDN controller events (which switch handled the packet, what action was taken, which rule applied)

The stats bar at the top shows running totals for packets, TCP, UDP, ICMP, forwarded, and dropped.

---

## The SDN simulation logic

Each packet is randomly assigned:
- Source and destination IP from a pool of four hosts
- Protocol: TCP, UDP, ICMP, ARP, HTTP, DNS, HTTPS, or FTP
- Size, TTL, port, and flags

The controller then makes a decision:
- FORWARD (60% probability) — packet passes through
- DROP (20% probability) — packet is discarded
- REDIRECT (20% probability) — packet is sent to a different port

This mirrors how a real OpenFlow controller processes flow table misses.

---

## Output screenshots

Screenshots of the running application are in the `output/` folder.

To add your own screenshots:

1. Take a screenshot of the browser at `http://localhost:8080`
2. Save the image file into the `output/` folder (e.g. `output/live-logger.png`)
3. Reference it in this README like this:

```markdown
![Live Logger](output/live-logger.png)
![Architecture Tab](output/architecture.png)
```

Example (add your actual images below):

```
output/
├── architecture.png     # How it works tab with diagram
├── live-logger.png      # Live Logger tab showing packet tables
└── demo-simulation.png  # Demo simulation running
```

---

## Files explained

**main.py** — Creates an `HTTPServer` bound to `0.0.0.0:8080` and calls `serve_forever()`. That is the entire file.

**server.py** — Contains the `Handler` class with a `do_GET()` method. Matches the URL path and either starts/stops the simulator thread, returns JSON data from the shared lists, or serves the static HTML file.

**simulator.py** — Defines `generate_packet()` which builds a random packet dictionary, and `capture_loop()` which runs in a thread, calling the packet generator and appending to the shared lists. A `threading.Lock` prevents the server and simulator from accessing the lists at the same time.

**static/index.html** — A single-file frontend with no build step. Switches between two tabs. Fetches `/data` every 800ms using `setInterval` and renders the results into HTML tables.

---

## Notes

- All data is in-memory. Restarting the server clears all logs.
- The simulator does not capture real network traffic. It generates synthetic packets for demonstration purposes.
- Tested on Python 3.9 and above.
