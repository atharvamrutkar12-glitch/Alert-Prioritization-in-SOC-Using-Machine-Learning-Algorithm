import requests
import random
import time
from datetime import datetime

API_URL = "http://127.0.0.1:5000/api/ingest-alert"

ALERT_TYPES = [
    "Port Scan",
    "Brute Force Login",
    "Malware Detected",
    "Suspicious DNS",
    "Multiple Failed Logins",
    "Possible Data Exfiltration",
    "DoS Attempt"
]

PROTOCOLS = ["TCP", "UDP", "ICMP"]
SENSORS = ["SIEM", "IDS", "Firewall", "EDR"]


def random_ip():
    return f"192.168.1.{random.randint(2, 254)}"


def generate_alert(i):
    return {
        "alert_id": f"LIVE-{100000+i}",
        "timestamp": datetime.now().isoformat(),
        "source_ip": random_ip(),
        "destination_ip": "10.0.0.5",
        "source_port": random.choice([22, 80, 443, 3389, 53, 445]),
        "destination_port": random.choice([22, 80, 443, 3389, 53, 445]),
        "protocol": random.choice(PROTOCOLS),
        "alert_type": random.choice(ALERT_TYPES),
        "severity": random.randint(1, 5),
        "event_count": random.randint(1, 60),
        "sensor": random.choice(SENSORS),
        "confidence": round(random.uniform(0.2, 0.98), 2),
    }


def main():
    print("✅ Live Alert Generator started...")
    print("📌 Sending alerts to:", API_URL)
    print("⛔ Press CTRL+C to stop\n")

    i = 1
    while True:
        alert = generate_alert(i)

        try:
            r = requests.post(API_URL, json=alert, timeout=5)
            print(f"[{i}] {r.status_code} -> {alert['alert_type']} | Sev={alert['severity']} | Src={alert['source_ip']}")
        except Exception as e:
            print(f"[{i}] ❌ Failed:", str(e))

        i += 1
        time.sleep(2)  # send every 2 seconds


if __name__ == "__main__":
    main()
