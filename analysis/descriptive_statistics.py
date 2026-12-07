
from pathlib import Path
import pandas as pd

# Locate the cleaned dataset
PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "cleaned_heart_rate_data.csv"

df = pd.read_csv(DATA_FILE)

# Calculate descriptive statistics per activity
statistics = df.groupby("activity")["heart_rate_bpm"].agg(
    ["count", "mean", "median", "std", "var", "min", "max"]
)

statistics = statistics.round(2)

print("===== HEART RATE DESCRIPTIVE STATISTICS =====")
print(statistics)

# Save results
output_file = PROJECT_DIR / "descriptive_statistics.csv"
statistics.to_csv(output_file)

print("\nStatistics saved to:", output_file)
