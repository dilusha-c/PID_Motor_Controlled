import matplotlib.pyplot as plt

pwm = [30, 50, 70]
rpm = [180, 210, 225] 

plt.plot(pwm, rpm, marker='o')

plt.xlabel("PWM (%)")
plt.ylabel("Steady-State RPM")
plt.title("PWM vs Speed")
plt.grid()

plt.savefig("pwm_vs_rpm.png")
plt.show()
