import RPi.GPIO as GPIO
import time
import csv
from collections import deque

# PIN SETUP
ENA = 18
IN1 = 23
IN2 = 24

ENC_A = 17
ENC_B = 27

# ENCODER
count = 0
ppr = 150

def encoder_callback(channel):
    global count
    count += 1

# PID PARAMETERS
Kp = 0.18
Ki = 0.06
Kd = 0.10

BASE_PWM = 15
MAX_PWM = 60

setpoint = 130
run_time = 20

integral = 0
derivative = 0
last_rpm = 0

dt = 0.2
alpha = 0.6
beta = 0.5

max_safe_rpm = 250

# FILTER
rpm_filtered = 0
rpm_buffer = deque(maxlen=5)

# SOFT START 
ramp_time = 2.0

# NEW: jitter storage
jitter_list = []

# GPIO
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

# CSV
file = open("pid_data.csv", "w", newline="")
writer = csv.writer(file)
writer.writerow(["time", "rpm", "setpoint", "pwm"])

# NEW: jitter CSV
jitter_file = open("jitter_data.csv", "w", newline="")
jitter_writer = csv.writer(jitter_file)
jitter_writer.writerow(["time", "loop_dt"])

print(f"Running PID with setpoint = {setpoint}")

# START
pwm.ChangeDutyCycle(BASE_PWM)
time.sleep(1)

count = 0
start_time = time.time()
last_time = start_time

# NEW: for jitter measurement
prev_loop_time = time.time()

try:
    while True:
        current_time = time.time()
        t = current_time - start_time

        # NEW: measure loop timing (real dt)
        loop_dt = current_time - prev_loop_time
        prev_loop_time = current_time

        # SAVE jitter
        jitter_list.append(loop_dt)
        jitter_writer.writerow([t, loop_dt])

        # PRINT jitter (observe output)
        print(f"[JITTER] Loop dt = {loop_dt:.4f} s")

        if current_time - last_time >= dt:

            # RAW RPM
            temp = count
            count = 0
            raw_rpm = (temp * 60) / ppr

            # EXP FILTER
            rpm_filtered = beta * raw_rpm + (1 - beta) * rpm_filtered

            # MOVING AVG
            rpm_buffer.append(rpm_filtered)
            rpm = sum(rpm_buffer) / len(rpm_buffer)

            # SOFT START
            if t < ramp_time:
                current_sp = setpoint * (t / ramp_time)
            else:
                current_sp = setpoint

            # ERROR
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

            # LIMIT + ANTI-WINDUP
            if output > MAX_PWM:
                output = MAX_PWM
                integral -= error * dt

            elif output < 0:
                output = 0
                integral -= error * dt

            pwm.ChangeDutyCycle(output)

            # LOG
            print(f"t={t:.2f}s | RPM={rpm:.2f} | PWM={output:.2f}")
            writer.writerow([t, rpm, current_sp, output])

            last_rpm = rpm
            last_time = current_time

            # SAFETY
            if rpm > max_safe_rpm:
                print("Overspeed!")
                pwm.ChangeDutyCycle(0)
                break

        if t > run_time:
            break

except KeyboardInterrupt:
    pass

# CLEANUP
file.close()
jitter_file.close()   # NEW
GPIO.remove_event_detect(ENC_A)
pwm.stop()
GPIO.cleanup()

print("Done. Data saved to pid_data.csv and jitter_data.csv")
