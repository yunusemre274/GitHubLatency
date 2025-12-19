import pandas as pd
import matplotlib.pyplot as plt

# CSV'yi oku
df = pd.read_csv("benchmarks/latency.csv")

# Timestamp'ı datetime yap
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Grafik
plt.figure(figsize=(10, 4))
plt.plot(df["timestamp"], df["latency"], marker="o")
plt.title("Local LLM Inference Latency")
plt.xlabel("Time")
plt.ylabel("Seconds")
plt.grid(True)
plt.tight_layout()

# Kaydet
plt.savefig("benchmarks/assets/latency.png")
plt.close()
