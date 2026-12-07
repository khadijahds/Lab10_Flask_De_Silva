
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "cleaned_heart_rate_data.csv"

df = pd.read_csv(DATA_FILE)

# Limit points per activity for smoother animation
activities = ["AEROBIC", "ANAEROBIC", "STRESS"]
sampled_data = {}

for activity in activities:
    group = df[df["activity"] == activity]
    group = group.sort_values("time_seconds")

    sampled_data[activity] = (
        group.groupby("time_seconds")["heart_rate_bpm"]
        .mean()
        .iloc[::10]
        .head(100)
    )

fig, ax = plt.subplots(figsize=(9, 5))

lines = {}

for activity in activities:
    line, = ax.plot([], [], label=activity)
    lines[activity] = line

ax.set_title("Animated Heart Rate Changes by Activity")
ax.set_xlabel("Time (seconds)")
ax.set_ylabel("Heart Rate (BPM)")
ax.legend()
ax.grid(True)

ax.set_xlim(0, max(data.index.max() for data in sampled_data.values()))
ax.set_ylim(40, 200)

def update(frame):
    for activity in activities:
        data = sampled_data[activity].iloc[:frame + 1]

        lines[activity].set_data(
            data.index,
            data.values
        )

    return list(lines.values())

animation = FuncAnimation(
    fig,
    update,
    frames=100,
    interval=100,
    blit=True
)

output_file = PROJECT_DIR / "heart_rate_animation.gif"

animation.save(
    output_file,
    writer=PillowWriter(fps=10)
)

plt.close(fig)

print("Animation saved to:", output_file)
