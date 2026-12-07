
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "cleaned_heart_rate_data.csv"

df = pd.read_csv(DATA_FILE)

# Calculate average heart rate
average_hr = df.groupby("activity")["heart_rate_bpm"].mean()

# Create bar chart
plt.figure(figsize=(8, 5))
average_hr.plot(kind="bar")

plt.title("Average Heart Rate by Activity")
plt.xlabel("Activity")
plt.ylabel("Heart Rate (BPM)")
plt.xticks(rotation=0)
plt.tight_layout()

# Save chart
output_file = PROJECT_DIR / "average_heart_rate.png"
plt.savefig(output_file, dpi=300)
plt.show()

print("Chart saved to:", output_file)


# Second visualization: Heart Rate Over Time

plt.figure(figsize=(10, 5))

for activity in df["activity"].unique():
    sample = df[df["activity"] == activity].groupby(
        "time_seconds"
    )["heart_rate_bpm"].mean()

    plt.plot(sample.index, sample.values, label=activity)

plt.title("Heart Rate Changes Over Time")
plt.xlabel("Time (seconds)")
plt.ylabel("Heart Rate (BPM)")
plt.legend()
plt.tight_layout()

output_file = PROJECT_DIR / "heart_rate_over_time.png"
plt.savefig(output_file, dpi=300)
plt.show()

print("Line chart saved to:", output_file)


# Third visualization: Heart Rate Distribution

plt.figure(figsize=(8, 5))

df.boxplot(
    column="heart_rate_bpm",
    by="activity"
)

plt.title("Heart Rate Distribution by Activity")
plt.suptitle("")
plt.xlabel("Activity")
plt.ylabel("Heart Rate (BPM)")
plt.tight_layout()

output_file = PROJECT_DIR / "heart_rate_distribution.png"
plt.savefig(output_file, dpi=300)
plt.show()

print("Box plot saved to:", output_file)
