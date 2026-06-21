import RPi.GPIO as GPIO
import time
import csv
from collections import deque

# ================= PIN SETUP =================
ENA = 18
IN1 = 23
IN2 = 24

ENC_A = 17
ENC_B = 27


# ================= GET SETPOINT =================
def get_setpoint():
    while True:
        try:
            sp = float(input("Enter setpoint (RPM): "))
            if sp <= 0:
                print("Setpoint must be positive!")
            else:
                return sp
        except ValueError:
            print("Invalid number! Try again.")


# ================= OPEN LOOP =================
def open_loop():
    GPIO.setmode(GPIO.BCM)

    GPIO.setup(ENA, GPIO.OUT)
    GPIO.setup(IN1, GPIO.OUT)
    GPIO.setup(IN2, GPIO.OUT)

    pwm = GPIO.PWM(ENA, 1000)
    pwm.start(0)

    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)

    try:
        speed = float(input("Enter PWM (0-100): "))
        pwm.ChangeDutyCycle(speed)
        print(f"Running at {speed}% duty cycle")
        time.sleep(5)

    except KeyboardInterrupt:
        pass

    pwm.stop()
    GPIO.cleanup()
    print("Open Loop Finished")


# ================= PID CONTROL =================
def pid_control(setpoint):
    count = 0
    ppr = 150

    def encoder_callback(channel):
        nonlocal count
        count += 1

    # PID PARAMETERS
    Kp = 0.18
    Ki = 0.06
    Kd = 0.10

    BASE_PWM = 15
    MAX_PWM = 80
    run_time = 20

    integral = 0
    derivative = 0
    last_rpm = 0

    dt = 0.2
    alpha = 0.6
    beta = 0.5

    max_safe_rpm = 250

    rpm_filtered = 0
    rpm_buffer = deque(maxlen=5)

    ramp_time = 2.0

    # GPIO setup
    GPIO.setmode(GPIO.BCM)

    GPIO.setup(ENA, GPIO.OUT)
    GPIO.setup(IN1, GPIO.OUT)
    GPIO.setup(IN2, GPIO.OUT)

    GPIO.setup(ENC_A, GPIO.IN)
    GPIO.setup(ENC_B, GPIO.IN)

    pwm = GPIO.PWM(ENA, 1000)
    pwm.start(0)

    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)

    GPIO.add_event_detect(ENC_A, GPIO.RISING, callback=encoder_callback)

    # CSV LOG
    file = open("pid_data.csv", "w", newline="")
    writer = csv.writer(file)
    writer.writerow(["time", "rpm", "setpoint", "pwm"])

    print(f"PID started with setpoint = {setpoint}")

    pwm.ChangeDutyCycle(BASE_PWM)
    time.sleep(1)

    count = 0
    start_time = time.time()
    last_time = start_time

    try:
        while True:
            current_time = time.time()
            t = current_time - start_time

            if current_time - last_time >= dt:

                # RPM calculation (UNCHANGED)
                temp = count
                count = 0
                raw_rpm = (temp * 60) / ppr

                # filtering
                rpm_filtered = beta * raw_rpm + (1 - beta) * rpm_filtered
                rpm_buffer.append(rpm_filtered)
                rpm = sum(rpm_buffer) / len(rpm_buffer)

                # soft start
                if t < ramp_time:
                    current_sp = setpoint * (t / ramp_time)
                else:
                    current_sp = setpoint

                error = current_sp - rpm

                if abs(error) < 0.5:
                    error = 0

                # PID
                P = Kp * error

                integral += error * dt
                I = Ki * integral

                raw_derivative = -(rpm - last_rpm) / dt
                derivative = alpha * raw_derivative + (1 - alpha) * derivative
                D = Kd * derivative

                output = BASE_PWM + P + I + D

                # limits
                if output > MAX_PWM:
                    output = MAX_PWM
                    integral -= error * dt
                elif output < 0:
                    output = 0
                    integral -= error * dt

                pwm.ChangeDutyCycle(output)

                print(f"t={t:.2f}s | RPM={rpm:.2f} | PWM={output:.2f}")
                writer.writerow([t, rpm, current_sp, output])

                last_rpm = rpm
                last_time = current_time

                # safety
                if rpm > max_safe_rpm:
                    print("Overspeed!")
                    break

            if t > run_time:
                break

    except KeyboardInterrupt:
        pass

    # cleanup
    file.close()
    GPIO.remove_event_detect(ENC_A)
    pwm.stop()
    GPIO.cleanup()

    print("PID finished. Data saved.")

    # ===== PLOTTING =====
    plot_pid()


# ================= PLOTTING =================
def plot_pid():
    import matplotlib.pyplot as plt
    import csv
    import numpy as np

    time_data = []
    rpm_data = []
    setpoint_data = []
    pwm_data = []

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

    ss = np.mean(rpm[-10:])
    sse = abs(ss - sp[-1])

    peak = np.max(rpm)
    os = ((peak - ss) / ss) * 100

    y10 = 0.1 * ss
    y90 = 0.9 * ss

    t1 = t[np.where(rpm >= y10)[0][0]]
    t2 = t[np.where(rpm >= y90)[0][0]]
    tr = t2 - t1

    upper = ss * 1.02
    lower = ss * 0.98

    ts = t[-1]
    for i in range(len(rpm)):
        if np.all((rpm[i:] >= lower) & (rpm[i:] <= upper)):
            ts = t[i]
            break

    print("\n===== PID PERFORMANCE =====")
    print(f"Steady State: {ss:.2f} RPM")
    print(f"Settling Time: {ts:.2f} s")
    print(f"Rise Time: {tr:.2f} s")
    print(f"Overshoot: {os:.2f} %")
    print(f"Steady-State Error: {sse:.2f} RPM")

    # Plot 1
    plt.figure()
    plt.plot(t, rpm, label="Measured RPM")
    plt.plot(t, sp, linestyle="--", label="Setpoint")
    plt.axhline(ss, linestyle="--")
    plt.axvline(ts, linestyle="--")
    plt.xlabel("Time (s)")
    plt.ylabel("RPM")
    plt.title("RPM vs Time")
    plt.legend()
    plt.grid()
    plt.show()

    # Plot 2
    plt.figure()
    plt.plot(t, pwm)
    plt.xlabel("Time (s)")
    plt.ylabel("PWM")
    plt.title("PWM vs Time")
    plt.grid()
    plt.show()

    # Plot 3
    error = sp - rpm
    plt.figure()
    plt.plot(t, error)
    plt.axhline(0, linestyle="--")
    plt.xlabel("Time (s)")
    plt.ylabel("Error")
    plt.title("Error vs Time")
    plt.grid()
    plt.show()


# ================= MENU =================
def menu():
    while True:
        print("\n===== MENU =====")
        print("1. Open Loop")
        print("2. PID")
        print("3. Exit")

        choice = input("Select: ")

        if choice == "1":
            open_loop()

        elif choice == "2":
            sp = get_setpoint()
            pid_control(sp)

        elif choice == "3":
            print("Exiting...")
            break

        else:
            print("Invalid option")


# ================= RUN =================
if __name__ == "__main__":
    menu()