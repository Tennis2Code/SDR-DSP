import numpy as np
import matplotlib.pyplot as plt
#create signal in time domain, sine wave with 100 sample points, .15 controls how fast wave oscillates
#make sine wave at .15Hz

#Creates an array of 100 nums (x values)
Fs = 1 # Hz
N = 100 # number of points to simulate, and our FFT size


t = np.arange(100)
#np.pi constant
# multiplying is frequency of sine qave
#np.sin() calculates sine of all values
s = np.sin(0.15*2*np.pi*t)

#function that tappers to zero on both ends
s = s * np.hamming(100)
# Using numPys FFT function S = np.fft.fft(s)
# Converting signal from time to frequency domain
S = np.fft.fftshift(np.fft.fft(s))
print(S)

# caclulate magnitude and phase
# abs() function for magnitude of complex num
# np.angle() returns phase in units of radians
S_mag = np.abs(S)
S_phase = np.angle(S)
f = np.arange(Fs/-2, Fs/2, Fs/N)
plt.figure(0)
plt.plot(f, S_mag,'.-')
plt.figure(1)
plt.plot(f, S_phase,'.-')
plt.show()