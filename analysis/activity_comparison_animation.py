
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "cleaned_heart_rate_data.csv"

df = pd.read_csv(DATA_FILE)

activities = ["AEROBIC", "ANAEROBIC", "STRESS"]
activity_data = {}

for activity in activities:
    group = df[df["activity"] == activity]

    activity_data[activity] = (
        group.groupby("time_seconds")["heart_rate_bpm"]
        .mean()
        .iloc[::10]
        .head(100)
    )

fig, ax = plt.subplots(figsize=(9, 5))

bars = ax.bar(activities, [0, 0, 0])

ax.set_ylim(0, 120)
ax.set_title("Animated Average Heart Rate Comparison")
ax.set_xlabel("Activity")
ax.set_ylabel("Average Heart Rate (BPM)")

def update(frame):
    values = [
        activity_data[activity].iloc[:frame + 1].mean()
        for activity in activities
    ]

    for bar, value in zip(bars, values):
        bar.set_height(value)

    return bars

animation = FuncAnimation(
    fig,
    update,
    frames=100,
    interval=100,
    blit=True
)

output_file = PROJECT_DIR / "activity_comparison_animation.gif"

animation.save(
    output_file,
    writer=PillowWriter(fps=10)
)

plt.close(fig)

print("Second animation saved to:", output_file)
