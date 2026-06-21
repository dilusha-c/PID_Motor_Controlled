import matplotlib.pyplot as plt
import csv

def load_data(filename):
    t = []
    rpm = []
    with open(filename, 'r') as file:
        reader = csv.reader(file)
        next(reader)
        for row in reader:
            t.append(float(row[0]))
            rpm.append(float(row[1]))
    return t, rpm

t30, r30 = load_data("data_pwm_30.csv")
t50, r50 = load_data("data_pwm_50.csv")
t70, r70 = load_data("data_pwm_70.csv")

plt.plot(t30, r30, label="PWM 30%")
plt.plot(t50, r50, label="PWM 50%")
plt.plot(t70, r70, label="PWM 70%")

plt.xlabel("Time (s)")
plt.ylabel("RPM")
plt.title("Open-loop Step Response")
plt.legend()
plt.grid()

plt.savefig("step_response.png")  # save for report
plt.show()
