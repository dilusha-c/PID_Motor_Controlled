import RPi.GPIO as GPIO
import time
import csv

# ================= PIN SETUP =================
ENA = 18
IN1 = 23
IN2 = 24

ENC_A = 17
ENC_B = 27

# ================= ENCODER =================
count = 0
pulses_per_revolution = 600   # VERIFY!

def encoder_callback(channel):
    global count
    if GPIO.input(ENC_B) == 0:
        count += 1
    else:
        count -= 1

# ================= SETTINGS =================
fixed_pwm = 60        # ?? CHANGE THIS (0–100)
max_safe_rpm = 200

# ================= FILTER =================
rpm = 0
alpha = 0.7

# ================= GPIO =================
GPIO.setmode(GPIO.BCM)

GPIO.setup(ENA, GPIO.OUT)
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)

GPIO.setup(ENC_A, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(ENC_B, GPIO.IN, pull_up_down=GPIO.PUD_UP)

pwm = GPIO.PWM(ENA, 1000)
pwm.start(0)

GPIO.output(IN1, GPIO.HIGH)
GPIO.output(IN2, GPIO.LOW)

GPIO.add_event_detect(ENC_A, GPIO.RISING, callback=encoder_callback)

# ================= CSV =================
file = open("mode1_fixed_pwm.csv", "w", newline="")
writer = csv.writer(file)
writer.writerow(["time", "rpm", "pwm"])

print(f"Running Mode 1: FIXED PWM = {fixed_pwm}%")

# ================= START =================
pwm.ChangeDutyCycle(fixed_pwm)
time.sleep(1)

count = 0
start_time = time.time()
last_time = start_time

dt = 0.2

try:
    while True:
        current_time = time.time()

        if current_time - last_time >= dt:

            # ===== READ ENCODER =====
            temp = count
            count = 0

            # ===== RPM =====
            raw_rpm = abs((temp / pulses_per_revolution) * (60 / dt))
            rpm = alpha * rpm + (1 - alpha) * raw_rpm

            t = current_time - start_time

            print(f"t={t:.2f}s | RPM={rpm:.2f} | PWM={fixed_pwm}")

            writer.writerow([t, rpm, fixed_pwm])

            last_time = current_time

            # ===== SAFETY =====
            if rpm > max_safe_rpm:
                print("Safety Cutoff: Overspeed!")
                pwm.ChangeDutyCycle(0)
                break

        if current_time - start_time > 10:
            break

except KeyboardInterrupt:
    pass

# ================= CLEANUP =================
file.close()
GPIO.remove_event_detect(ENC_A)
pwm.stop()
GPIO.cleanup()

print("Test finished. Data saved to mode1_fixed_pwm.csv")
