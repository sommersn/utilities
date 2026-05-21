import subprocess
import csv
import re
from datetime import datetime

INPUT_FILE = "devices.txt"
FAILED_FILE = "failed_devices.txt"

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
CSV_FILE = f"ping_results_{timestamp}.csv"

def ping_device(target):
    try:
        result = subprocess.run(
            ["ping", "-n", "2", target],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        output = result.stdout

        success = "TTL=" in output.upper()
        packet_loss = "Unknown"
        loss_match = re.search(r"(\d+)% loss", output)

        if loss_match:
            packet_loss = loss_match.group(1) + "%"
        
        avg_latency = "N/A"

        latency_match = re.search(r"Average = (\d+)ms", output)

        if latency_match:
            avg_latency = latency_match.group(1) + "ms"
        
        return (
            "OK" if success else "FAIL",
            packet_loss,
            avg_latency
        )
    
    except Exception as e:
        return ("ERROR", "N/A", str(e))

def parse_device_line(line):
    """
    Supports:
      hostname ip
      OR
      ip-only
    """

    parts = line.split()

    if len(parts) == 2:
        return parts[0], parts[1]

    return parts[0], parts[0]


def main():

    failed_devices = []

    # Read device file
    with open(INPUT_FILE, "r") as f:
        device_lines = [line.strip() for line in f if line.strip()]

    print(f"\nLoaded {len(device_lines)} devices.\n")

    # Open CSV output
    with open(CSV_FILE, "w", newline="") as csvfile:

        writer = csv.writer(csvfile)

        # CSV Header
        writer.writerow([
            "Hostname",
            "IP/Target",
            "Status",
            "Packet Loss",
            "Average Latency"
        ])

        # Process devices
        for line in device_lines:

            hostname, target = parse_device_line(line)

            print(f"Pinging {hostname} ({target})...", end=" ")

            status, packet_loss, latency = ping_device(target)

            print(status)

            # Write CSV row
            writer.writerow([
                hostname,
                target,
                status,
                packet_loss,
                latency
            ])

            # Track failures
            if status != "OK":
                failed_devices.append(f"{hostname} {target}")

    # Write failed devices file
    with open(FAILED_FILE, "w") as f:
        for device in failed_devices:
            f.write(device + "\n")

    print("\nCompleted.")
    print(f"CSV report: {CSV_FILE}")
    print(f"Failed devices: {FAILED_FILE}")


if __name__ == "__main__":
    main()