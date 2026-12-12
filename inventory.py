import json
import csv

def load_servers(filename):
    try:
        with open(filename, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: {filename} not found!")
    except json.JSONDecodeError:
        print(f"Error: {filename} is not valid JSON!")
    return None

def count_status(servers):
    running = 0
    stopped = 0
    for s in servers:
        if str(s.get("status", "")).strip().lower() == "running":
            running += 1
        else:
            stopped += 1
    return running, stopped

def find_missing_owner(servers):
    missing = []
    for s in servers:
        tags = s.get("tags") or {}
        owner = tags.get("owner")
        if owner is None or str(owner).strip() == "":
            missing.append(s.get("name", "unknown"))
    return missing

def find_high_cpu(servers, threshold=80):
    flagged = []
    for s in servers:
        try:
            cpu = float(s.get("cpu", 0))
        except (TypeError, ValueError):
            continue
        if cpu >= threshold:
            flagged.append(s)
    return flagged

def save_report(flagged, filename="report.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "env", "status", "cpu"])
        for s in flagged:
            writer.writerow([s.get("name", ""), s.get("env", ""), s.get("status", ""), s.get("cpu", "")])
    print(f"Report saved to {filename}")

def main():
    servers = load_servers("servers.json")
    if not servers:
        print("No servers to process.")
        return
    running, stopped = count_status(servers)
    missing = find_missing_owner(servers)
    flagged = find_high_cpu(servers)
    print(f"Servers: {len(servers)}")
    print(f"Running: {running}")
    print(f"Stopped: {stopped}")
    print(f"Missing owner tag: {', '.join(missing) if missing else 'None'}")
    print(f"High CPU (80%+): {', '.join(s.get('name', 'unknown') for s in flagged) if flagged else 'None'}")
    save_report(flagged)

if __name__ == "__main__":
    main()