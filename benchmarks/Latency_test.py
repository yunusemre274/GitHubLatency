import csv
import time
import requests
from datetime import datetime
from pathlib import Path

try:
    import psutil
except ImportError:
    psutil = None

MODEL = "llama3"
URL = "http://localhost:11434/api/generate"
PROMPT = "Explain AI latency in one sentence."

CSV_PATH = Path("benchmarks/latency.csv")
CSV_PATH.parent.mkdir(parents=True, exist_ok=True)


if not CSV_PATH.exists() or CSV_PATH.stat().st_size == 0:
    with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "latency_s", "cpu_percent", "ram_used_gb", "ram_total_gb", "model"])

cpu_percent = ""
ram_used_gb = ""
ram_total_gb = ""
if psutil:
    cpu_percent = round(psutil.cpu_percent(interval=0.2), 1)
    vm = psutil.virtual_memory()
    ram_used_gb = round((vm.total - vm.available) / (1024**3), 2)
    ram_total_gb = round(vm.total / (1024**3), 2)


start = time.time()
requests.post(
    URL,
    json={"model": MODEL, "prompt": PROMPT, "stream": False},
    timeout=120
)
latency_s = round(time.time() - start, 3)

with CSV_PATH.open("a", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([datetime.now().isoformat(), latency_s, cpu_percent, ram_used_gb, ram_total_gb, MODEL])

print("Latency(s):", latency_s)
print("CPU(%):", cpu_percent)
print("RAM(GB):", ram_used_gb, "/", ram_total_gb)
