import RPi.GPIO as GPIO
import time
import csv

# PIN SETUP 
ENA = 18
IN1 = 23
IN2 = 24

ENC_A = 17
ENC_B = 27

# ENCODER 
count = 0
pulses_per_revolution = 150

def encoder_callback(channel):
    global count
    count += 1

# GPIO SETUP 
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

# TEST SETTINGS 
duty = 70 

start_time = time.time()
last_time = start_time

# CSV LOG 
file = open(f"data_pwm_{duty}.csv", "w", newline="")
writer = csv.writer(file)
writer.writerow(["time", "rpm"])

print(f"Running Mode 1 test at PWM = {duty}%")

try:
    pwm.ChangeDutyCycle(duty)

    while True:
        current_time = time.time()

        if current_time - last_time >= 0.2:
            temp = count
            count = 0

            rpm = (temp * 60) / pulses_per_revolution

            t = current_time - start_time

            print(f"t={t:.2f}s | RPM={rpm:.2f}")

            writer.writerow([t, rpm])

            last_time = current_time

        # stop after 10 seconds
        if current_time - start_time > 10:
            break

except KeyboardInterrupt:
    pass

file.close()
pwm.stop()
GPIO.cleanup()
