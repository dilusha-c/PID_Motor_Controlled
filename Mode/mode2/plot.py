import matplotlib.pyplot as plt
import csv
import numpy as np

time_data = []
rpm_data = []
setpoint_data = []
pwm_data = []

# ===== READ CSV =====
with open("pid_data.csv", "r") as file:
    reader = csv.DictReader(file)
    for row in reader:
        time_data.append(float(row["time"]))
        rpm_data.append(float(row["rpm"]))
        setpoint_data.append(float(row["setpoint"]))
        pwm_data.append(float(row["pwm"]))

t = np.array(time_data)
rpm = np.array(rpm_data)
sp = np.array(setpoint_data)
pwm = np.array(pwm_data)

# ================= CALCULATIONS =================

# Steady state
ss = np.mean(rpm[-10:])

# Steady-state error
sse = abs(ss - sp[-1])

# Overshoot
peak = np.max(rpm)
os = ((peak - ss) / ss) * 100

# Rise time (10% ? 90%)
y10 = 0.1 * ss
y90 = 0.9 * ss

t1 = t[np.where(rpm >= y10)[0][0]]
t2 = t[np.where(rpm >= y90)[0][0]]
tr = t2 - t1

# Settling time( band, robust)
upper = ss * 1.02
lower = ss * 0.98

ts = t[-1]
for i in range(len(rpm)):
    if np.all((rpm[i:] >= lower) & (rpm[i:] <= upper)):
        ts = t[i]
        break

# ================= PRINT RESULTS =================
print("\n===== PID PERFORMANCE =====")
print(f"Steady State: {ss:.2f} RPM")
print(f"Settling Time: {ts:.2f} s")
print(f"Rise Time: {tr:.2f} s")
print(f"Overshoot: {os:.2f} %")
print(f"Steady-State Error: {sse:.2f} RPM")

# ================= PLOT 1 =================
plt.figure()
plt.plot(t, rpm, label="Measured RPM")
plt.plot(t, sp, linestyle="--", label="Setpoint")

plt.axhline(ss, linestyle="--", color="gray")
plt.axvline(ts, linestyle="--", color="purple")

plt.xlabel("Time (s)")
plt.ylabel("RPM")
plt.title("PID Speed Control: RPM vs Time")
plt.legend()
plt.grid()

plt.savefig("rpm_vs_time.png")
plt.show()

# ================= PLOT 2 =================
plt.figure()
plt.plot(t, pwm)

plt.xlabel("Time (s)")
plt.ylabel("PWM (%)")
plt.title("Control Output (PWM) vs Time")
plt.grid()

plt.savefig("pwm_vs_time.png")
plt.show()

# ================= PLOT 3 =================
error = sp - rpm

plt.figure()
plt.plot(t, error)
plt.axhline(0, linestyle="--", color="gray")

plt.xlabel("Time (s)")
plt.ylabel("Error (RPM)")
plt.title("Control Error vs Time")
plt.grid()

plt.savefig("error_vs_time.png")
plt.show()
