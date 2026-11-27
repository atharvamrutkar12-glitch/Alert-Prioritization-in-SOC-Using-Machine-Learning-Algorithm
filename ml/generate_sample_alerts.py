import requests
import random
from datetime import datetime, timedelta

API_URL = "http://127.0.0.1:5000/api/ingest-alert"

ALERT_TYPES = ["Port Scan", "Brute Force Login", "Malware Detected", "Suspicious DNS", "Failed Login Flood"]
PROTOCOLS = ["TCP", "UDP"]
SENSORS = ["IDS", "SIEM", "Firewall", "EDR"]


def random_ip():
    return f"192.168.1.{random.randint(2, 254)}"


def main():
    base_time = datetime.now()

    for i in range(1, 21):
        alert = {
            "alert_id": f"ALRT-{1000+i}",
            "timestamp": (base_time - timedelta(minutes=random.randint(1, 500))).isoformat(),
            "source_ip": random_ip(),
            "destination_ip": "10.0.0.5",
            "source_port": random.choice([22, 80, 443, 3389, 53]),
            "destination_port": random.choice([22, 80, 443, 3389, 53]),
            "protocol": random.choice(PROTOCOLS),
            "alert_type": random.choice(ALERT_TYPES),
            "severity": random.randint(1, 5),
            "event_count": random.randint(1, 50),
            "sensor": random.choice(SENSORS),
            "confidence": round(random.uniform(0.2, 0.95), 2),
        }

        r = requests.post(API_URL, json=alert)
        print(i, r.status_code, r.json())

    print("\n✅ Sample alerts ingestion completed.")


if __name__ == "__main__":
    main()
