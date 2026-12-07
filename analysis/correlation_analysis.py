
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "cleaned_heart_rate_data.csv"

df = pd.read_csv(DATA_FILE)

# Calculate correlation between time and heart rate
correlation = df.groupby("activity").apply(
    lambda group: group["time_seconds"].corr(
        group["heart_rate_bpm"]
    ),
    include_groups=False
)

print("===== HEART RATE CORRELATION ANALYSIS =====")
print(correlation.round(4))

# Save results
output_file = PROJECT_DIR / "correlation_results.csv"
correlation.to_csv(output_file, header=["correlation"])

print("\nResults saved to:", output_file)
