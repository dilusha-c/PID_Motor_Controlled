import csv
import matplotlib.pyplot as plt

time_data = []
dt_data = []

with open("jitter_data.csv", "r") as file:
    reader = csv.DictReader(file)
    for row in reader:
        time_data.append(float(row["time"]))
        dt_data.append(float(row["loop_dt"]))

plt.figure()
plt.plot(time_data, dt_data)

plt.title("Loop Timing Jitter")
plt.xlabel("Time (s)")
plt.ylabel("Loop dt (s)")

plt.grid()
plt.show()