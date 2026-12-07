
from pathlib import Path
import pandas as pd

# Locate the project and dataset folders
PROJECT_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_DIR / "Wearable_Dataset"

if not DATASET_DIR.exists():
    raise FileNotFoundError(
        f"Dataset folder not found: {DATASET_DIR}"
    )

activities = ["STRESS", "AEROBIC", "ANAEROBIC"]
all_records = []

# Read the heart-rate data
for activity in activities:
    activity_folder = DATASET_DIR / activity

    for participant_folder in activity_folder.iterdir():
        if not participant_folder.is_dir():
            continue

        hr_file = participant_folder / "HR.csv"

        if not hr_file.exists():
            continue

        raw_data = pd.read_csv(hr_file, header=None)

        start_time = raw_data.iloc[0, 0]
        sample_rate = float(raw_data.iloc[1, 0])

        heart_rates = pd.to_numeric(
            raw_data.iloc[2:, 0],
            errors="coerce"
        ).dropna().reset_index(drop=True)

        participant_data = pd.DataFrame({
            "activity": activity,
            "participant": participant_folder.name,
            "sample_index": range(len(heart_rates)),
            "time_seconds": (
                heart_rates.index / sample_rate
            ),
            "heart_rate_bpm": heart_rates
        })

        participant_data["session_start_utc"] = start_time

        all_records.append(participant_data)

# Combine all participants
if not all_records:
    raise ValueError("No heart-rate records were found.")

combined_data = pd.concat(
    all_records,
    ignore_index=True
)

# Save the combined dataset
output_file = (
    Path(__file__).resolve().parent
    / "cleaned_heart_rate_data.csv"
)

combined_data.to_csv(output_file, index=False)

print("Heart-rate data successfully collected!")
print("Total records:", len(combined_data))
print("\nRecords per activity:")
print(combined_data.groupby("activity").size())
print("\nPreview:")
print(combined_data.head())

print("\nSaved to:", output_file)
