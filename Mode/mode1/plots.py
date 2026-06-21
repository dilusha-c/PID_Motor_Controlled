import matplotlib.pyplot as plt
import csv
import numpy as np

#  LOAD DATA 
def load_data(filename):
    t, rpm = [], []
    with open(filename, 'r') as file:
        reader = csv.reader(file)
        next(reader)
        for row in reader:
            t.append(float(row[0]))
            rpm.append(float(row[1]))
    return np.array(t), np.array(rpm)

t30, r30 = load_data("data_pwm_30.csv")
t50, r50 = load_data("data_pwm_50.csv")
t70, r70 = load_data("data_pwm_70.csv")

#  CALCULATIONS 
def steady_state(rpm):
    return np.mean(rpm[-10:])

def find_tau(t, rpm):
    initial = rpm[0]
    final = steady_state(rpm)
    target = initial + 0.63 * (final - initial)

    idx = np.where(rpm >= target)[0][0]
    return t[idx], target

def settling_time(t, rpm):
    final = steady_state(rpm)
    upper = final * 1.02
    lower = final * 0.98

    window = 5  # allow noise

    for i in range(len(rpm) - window):
        segment = rpm[i:i+window]
        if np.all((segment >= lower) & (segment <= upper)):
            return t[i]

    return t[-1]

def rise_time(t, rpm):
    initial = rpm[0]
    final = steady_state(rpm)

    y10 = initial + 0.1 * (final - initial)
    y90 = initial + 0.9 * (final - initial)

    t1 = t[np.where(rpm >= y10)[0][0]]
    t2 = t[np.where(rpm >= y90)[0][0]]

    return t2 - t1

#  VALUES 
ss30 = steady_state(r30)
ss50 = steady_state(r50)
ss70 = steady_state(r70)

tau_t, tau_val = find_tau(t70, r70)
ts = settling_time(t70, r70)
tr = rise_time(t70, r70)

#  PLOT 
plt.figure(figsize=(12,10))

#  1. Multi Step Response 
plt.subplot(2,2,1)
plt.plot(t30, r30, label="PWM 30%")
plt.plot(t50, r50, label="PWM 50%")
plt.plot(t70, r70, label="PWM 70%")

plt.axhline(ss30, linestyle='--', alpha=0.5)
plt.axhline(ss50, linestyle='--', alpha=0.5)
plt.axhline(ss70, linestyle='--', alpha=0.5)

plt.title("Open-loop Step Response")
plt.xlabel("Time (s)")
plt.ylabel("RPM")
plt.legend()
plt.grid()

#  2. Annotated Response 
plt.subplot(2,2,2)
plt.plot(t70, r70, color='green', label="PWM 70%")

plt.axhline(ss70, linestyle='--', color='red', label="Steady State")
plt.scatter(tau_t, tau_val, color='black')

if ts is not None:
    plt.axvline(ts, linestyle='--', color='purple')

plt.text(tau_t, tau_val, f"tau = {tau_t:.2f}s")
plt.text(ts, ss70*0.9, f"Ts = {ts:.2f}s")
plt.text(1, ss70*0.8, f"Tr = {tr:.2f}s")

plt.title("Step Response (Annotated)")
plt.xlabel("Time (s)")
plt.ylabel("RPM")
plt.legend()
plt.grid()

#  3. Gain Plot 
plt.subplot(2,2,3)

pwm = np.array([30, 50, 70])
rpm = np.array([ss30, ss50, ss70])

coeff = np.polyfit(pwm, rpm, 1)
fit = np.poly1d(coeff)

plt.plot(pwm, rpm, 'o', label="Data")
plt.plot(pwm, fit(pwm), '--', label=f"K = {coeff[0]:.2f}")

plt.title("PWM vs Speed (System Gain)")
plt.xlabel("PWM (%)")
plt.ylabel("RPM")
plt.legend()
plt.grid()

#  4. Clean Response 
plt.subplot(2,2,4)
plt.plot(t70, r70, color='green')

plt.title("Final Clean Response")
plt.xlabel("Time (s)")
plt.ylabel("RPM")
plt.grid()

#  FINAL 
plt.tight_layout()
plt.savefig("mode1_final.png")
plt.show()
