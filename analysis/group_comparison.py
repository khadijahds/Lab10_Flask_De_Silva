
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "cleaned_heart_rate_data.csv"

df = pd.read_csv(DATA_FILE)

comparison = df.groupby("activity")["heart_rate_bpm"].agg(
    ["count", "mean", "median", "std"]
).round(2)

print("===== HEART RATE GROUP COMPARISON =====")
print(comparison)

print("\n===== MEAN HEART RATE RANKING =====")
print(
    comparison["mean"]
    .sort_values(ascending=False)
)

output_file = PROJECT_DIR / "group_comparison.csv"
comparison.to_csv(output_file)

print("\nResults saved to:", output_file)
