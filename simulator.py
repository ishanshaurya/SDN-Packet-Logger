#!/usr/bin/env python3
# simulator.py — packet generation and SDN event simulation logic

import random
import time
import threading
import datetime

PROTOCOLS = ["TCP", "UDP", "ICMP", "ARP", "HTTP", "DNS", "HTTPS", "FTP"]
HOSTS = ["10.0.0.1", "10.0.0.2", "10.0.0.3", "192.168.1.10", "192.168.1.20", "172.16.0.5"]

packet_log = []
controller_events = []
log_lock = threading.Lock()
logging_active = False


def generate_packet():
    # Returns a fake packet dict with random src/dst/proto/size/ttl/flags; dst always differs from src.
    src = random.choice(HOSTS)
    dst = random.choice([h for h in HOSTS if h != src])
    proto = random.choice(PROTOCOLS)
    port_map = {
        "TCP": 80, "UDP": 53, "HTTP": 80,
        "HTTPS": 443, "FTP": 21, "DNS": 53,
        "ICMP": 0, "ARP": 0
    }
    return {
        "id":        len(packet_log) + 1,
        "timestamp": datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3],
        "src_ip":    src,
        "dst_ip":    dst,
        "protocol":  proto,
        "size":      random.randint(64, 1500),
        "dst_port":  port_map.get(proto, random.randint(1024, 65535)),
        "ttl":       random.randint(32, 128),
        "flags":     random.choice(["SYN", "ACK", "SYN-ACK", "FIN", "RST", "PSH+ACK", "-"])
    }


def sdn_event(pkt):
    # Returns a fake SDN flow-rule decision (weighted 3:1:1 FORWARD/DROP/REDIRECT) for the given packet.
    action = random.choice(["FORWARD", "FORWARD", "FORWARD", "DROP", "REDIRECT"])
    port   = random.randint(1, 8)
    sw     = f"sw{random.randint(1, 4)}"
    return {
        "timestamp": pkt["timestamp"],
        "switch":    sw,
        "packet_id": pkt["id"],
        "protocol":  pkt["protocol"],
        "action":    action,
        "out_port":  port,
        "rule":      f"Match {pkt['protocol']} -> {action} via port {port}"
    }


def capture_loop():
    # Background daemon loop: generates packet + SDN event every 0.3–0.8 s; caps both logs at 200 entries.
    global logging_active
    while logging_active:
        pkt = generate_packet()
        evt = sdn_event(pkt)
        with log_lock:
            packet_log.append(pkt)
            controller_events.append(evt)
            if len(packet_log) > 200:
                packet_log.pop(0)
            if len(controller_events) > 200:
                controller_events.pop(0)
        time.sleep(random.uniform(0.3, 0.8))
