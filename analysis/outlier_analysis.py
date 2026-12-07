
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "cleaned_heart_rate_data.csv"

df = pd.read_csv(DATA_FILE)

results = []

for activity, group in df.groupby("activity"):
    q1 = group["heart_rate_bpm"].quantile(0.25)
    q3 = group["heart_rate_bpm"].quantile(0.75)

    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    outliers = group[
        (group["heart_rate_bpm"] < lower) |
        (group["heart_rate_bpm"] > upper)
    ]

    results.append({
        "activity": activity,
        "lower_bound": lower,
        "upper_bound": upper,
        "outlier_count": len(outliers)
    })

results_df = pd.DataFrame(results).round(2)

print("===== HEART RATE OUTLIER ANALYSIS =====")
print(results_df.to_string(index=False))

output_file = PROJECT_DIR / "outlier_results.csv"
results_df.to_csv(output_file, index=False)

print("\nResults saved to:", output_file)

