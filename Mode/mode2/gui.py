import RPi.GPIO as GPIO
import time
import threading
import tkinter as tk
from collections import deque
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import csv

# ================= SETUP =================
os.makedirs("plots", exist_ok=True)

ENA, IN1, IN2, ENC_A = 18, 23, 24, 17
count = 0
ppr = 150

def encoder_callback(channel):
    global count
    count += 1

GPIO.setmode(GPIO.BCM)
GPIO.setup(ENA, GPIO.OUT)
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(ENC_A, GPIO.IN)

pwm = GPIO.PWM(ENA, 1000)
pwm.start(0)

GPIO.output(IN1, GPIO.HIGH)
GPIO.output(IN2, GPIO.LOW)
GPIO.add_event_detect(ENC_A, GPIO.RISING, callback=encoder_callback)

# ================= PID =================
Kp, Ki, Kd = 0.2, 0.3, 0.04
setpoint = 150
integral, last_error = 0, 0
running = False

# ================= DATA =================
time_data = deque(maxlen=200)
rpm_data = deque(maxlen=200)
set_data = deque(maxlen=200)

start_time = time.time()
last_time = start_time

overshoot = 0
settling_time = None

# ================= CSV =================
csv_file = open("plots/tuning_log.csv", "w", newline="")
writer = csv.writer(csv_file)
writer.writerow(["time","rpm","setpoint","kp","ki","kd"])

# ================= GUI =================
root = tk.Tk()
root.title("PID Dashboard")

# ===== LABELS =====
rpm_label = tk.Label(root, text="RPM: 0", font=("Arial", 14))
rpm_label.pack()

pwm_label = tk.Label(root, text="PWM: 0", font=("Arial", 14))
pwm_label.pack()

settle_label = tk.Label(root, text="Settling Time: --", font=("Arial", 12))
settle_label.pack()

overshoot_label = tk.Label(root, text="Overshoot: 0%", font=("Arial", 12))
overshoot_label.pack()

# ===== INPUT FIELDS =====
def create_input(label, default):
    tk.Label(root, text=label).pack()
    entry = tk.Entry(root)
    entry.insert(0, str(default))
    entry.pack()
    return entry

kp_entry = create_input("Kp", 0.2)
ki_entry = create_input("Ki", 0.3)
kd_entry = create_input("Kd", 0.04)
sp_entry = create_input("Setpoint", 150)

# ===== APPLY VALUES =====
def apply_values():
    global Kp, Ki, Kd, setpoint
    try:
        Kp = float(kp_entry.get())
        Ki = float(ki_entry.get())
        Kd = float(kd_entry.get())
        setpoint = float(sp_entry.get())
        print("Updated values")
    except:
        print("Invalid input")

tk.Button(root, text="Apply", command=apply_values).pack()

# ===== START / STOP =====
def start():
    global running, integral, count, start_time, last_time
    global settling_time, overshoot

    running = True
    integral = 0
    settling_time = None
    overshoot = 0

    pwm.ChangeDutyCycle(20)
    time.sleep(1)

    count = 0
    start_time = time.time()
    last_time = start_time

def stop():
    global running
    running = False
    pwm.ChangeDutyCycle(0)

tk.Button(root, text="Start", command=start).pack()
tk.Button(root, text="Stop", command=stop).pack()

# ===== CLEAR BUTTON =====
def clear_plot():
    global settling_time, overshoot
    global start_time, last_time, count, integral, last_error

    time_data.clear()
    rpm_data.clear()
    set_data.clear()

    settling_time = None
    overshoot = 0

    settle_label.config(text="Settling Time: --")
    overshoot_label.config(text="Overshoot: 0%")

    integral = 0
    last_error = 0
    count = 0

    start_time = time.time()
    last_time = start_time

    ax.cla()
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("RPM")
    ax.set_ylim(0, 200)
    ax.grid()

    global line1, line2
    line1, = ax.plot([], [], label="RPM")
    line2, = ax.plot([], [], '--', label="Setpoint")
    ax.legend()

    canvas.draw()

tk.Button(root, text="Clear Graph", command=clear_plot).pack()

# ================= PLOT =================
fig, ax = plt.subplots()

line1, = ax.plot([], [], label="RPM")
line2, = ax.plot([], [], '--', label="Setpoint")

ax.set_ylim(0, 200)
ax.set_xlabel("Time (s)")
ax.set_ylabel("RPM")
ax.legend()
ax.grid()

canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack()

# ================= PID LOOP =================
def pid_loop():
    global count, integral, last_error, last_time
    global overshoot, settling_time

    while True:
        if running:
            current_time = time.time()

            if current_time - last_time >= 0.2:
                temp = count
                count = 0

                rpm = (temp * 60) / ppr

                error = setpoint - rpm
                integral += error * 0.2
                derivative = (error - last_error) / 0.2

                output = (Kp * error) + (Ki * integral) + (Kd * derivative)
                output = max(0, min(100, output))

                pwm.ChangeDutyCycle(output)

                t = current_time - start_time

                time_data.append(t)
                rpm_data.append(rpm)
                set_data.append(setpoint)

                rpm_label.config(text=f"RPM: {rpm:.2f}")
                pwm_label.config(text=f"PWM: {output:.2f}")

                # ===== OVERSHOOT % =====
                if rpm > setpoint:
                    overshoot = max(overshoot, rpm - setpoint)
                    overshoot_percent = (overshoot / setpoint) * 100
                    overshoot_label.config(text=f"Overshoot: {overshoot_percent:.2f}%")

                # ===== SETTLING TIME =====
                if settling_time is None:
                    if abs(rpm - setpoint) < 0.02 * setpoint:
                        settling_time = t
                        settle_label.config(text=f"Settling Time: {settling_time:.2f}s")

                writer.writerow([t, rpm, setpoint, Kp, Ki, Kd])

                last_error = error
                last_time = current_time

        time.sleep(0.01)

# ================= UPDATE GRAPH =================
def update_plot():
    line1.set_data(time_data, rpm_data)
    line2.set_data(time_data, set_data)

    if len(time_data) > 0:
        ax.set_xlim(min(time_data), max(time_data))

    canvas.draw()
    root.after(100, update_plot)

# ================= THREAD =================
threading.Thread(target=pid_loop, daemon=True).start()

update_plot()
root.mainloop()

# ================= SAVE =================
fig.savefig("plots/final_response.png")

csv_file.close()
GPIO.cleanup()
