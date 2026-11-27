import pandas as pd
import json
from pathlib import Path
from datetime import datetime, timedelta
import random

RAW_TRAIN = Path("data/raw/UNSW_NB15_training-set.csv")
RAW_TEST = Path("data/raw/UNSW_NB15_testing-set.csv")

OUT_JSON = Path("data/processed/unsw_alerts.json")


def map_attack_to_alert_type(row):
    # UNSW uses attack_cat for attack category and label for benign/malicious
    attack_cat = str(row.get("attack_cat", "Normal"))
    label = int(row.get("label", 0))

    if label == 0:
        return "Benign Activity"

    # For malicious, map attack categories into SOC-style names
    mapping = {
        "Fuzzers": "Fuzzer Activity",
        "Analysis": "Suspicious Analysis Activity",
        "Backdoor": "Backdoor Attempt",
        "DoS": "Denial of Service",
        "Exploits": "Exploit Attempt",
        "Generic": "Generic Attack",
        "Reconnaissance": "Recon Activity",
        "Shellcode": "Shellcode Activity",
        "Worms": "Worm Activity",
    }

    return mapping.get(attack_cat, "Suspicious Activity")


def map_severity(row):
    """
    Create severity 1–5 based on dataset label + attack category
    """
    label = int(row.get("label", 0))
    attack_cat = str(row.get("attack_cat", "Normal"))

    if label == 0:
        return 1

    high_attacks = {"Backdoor", "Shellcode", "Worms", "Exploits"}
    medium_attacks = {"DoS", "Reconnaissance", "Analysis", "Fuzzers", "Generic"}

    if attack_cat in high_attacks:
        return 5
    if attack_cat in medium_attacks:
        return 4
    return 3


def map_confidence(row):
    """
    Confidence score (0–1). We approximate from label.
    """
    label = int(row.get("label", 0))
    if label == 0:
        return round(random.uniform(0.2, 0.6), 2)
    return round(random.uniform(0.7, 0.95), 2)


def map_protocol(row):
    # UNSW has proto like 'tcp', 'udp', 'icmp'
    proto = str(row.get("proto", "")).upper()
    if proto in ["TCP", "UDP", "ICMP"]:
        return proto
    return "TCP"


def generate_fake_ip(seed_val):
    # UNSW dataset doesn't always provide real IPs in CSV form
    random.seed(int(seed_val))
    return f"192.168.1.{random.randint(2, 254)}"


def convert_unsw_to_alerts(df, start_time):
    alerts = []
    current_time = start_time

    for idx, row in df.iterrows():
        alert = {
            "alert_id": f"UNSW-{idx}",
            "timestamp": current_time.isoformat(),
            "source_ip": generate_fake_ip(row.get("sport", idx + 10)),
            "destination_ip": "10.0.0.5",
            "source_port": int(row.get("sport", 0)) if pd.notna(row.get("sport", None)) else 0,
            "destination_port": int(row.get("dport", 0)) if pd.notna(row.get("dport", None)) else 0,
            "protocol": map_protocol(row),
            "alert_type": map_attack_to_alert_type(row),
            "severity": map_severity(row),
            "event_count": int(row.get("spkts", 1)) if pd.notna(row.get("spkts", None)) else 1,
            "sensor": "UNSW-NB15",
            "confidence": map_confidence(row),
            # Ground truth label for training (extra field)
            "true_label": "Attack" if int(row.get("label", 0)) == 1 else "Benign"
        }

        alerts.append(alert)
        current_time += timedelta(seconds=5)

    return alerts


def main():
    print("✅ Loading UNSW-NB15 dataset...")
    train_df = pd.read_csv(RAW_TRAIN)
    test_df = pd.read_csv(RAW_TEST)

    # Limit size for faster training (you can increase later)
    train_df = train_df.sample(n=5000, random_state=42)
    test_df = test_df.sample(n=2000, random_state=42)

    start_time = datetime.now() - timedelta(days=1)

    print("✅ Converting training data to alerts...")
    train_alerts = convert_unsw_to_alerts(train_df, start_time)

    print("✅ Converting testing data to alerts...")
    test_alerts = convert_unsw_to_alerts(test_df, start_time + timedelta(hours=4))

    all_alerts = train_alerts + test_alerts

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(all_alerts, f, indent=2)

    print(f"✅ Done. Saved {len(all_alerts)} alert records to:")
    print(f"   {OUT_JSON}")


if __name__ == "__main__":
    main()
