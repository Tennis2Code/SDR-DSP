# Converting a value to dB
x_db = 10.0 * np.log10(x)  # Convert linear value x to decibels

# Converting from dB back to linear
x = 10.0 ** (x_db / 10.0)  # Convert dB value back to linear scale

# Generate and plot Gaussian noise in time domain
import numpy as np
import matplotlib.pyplot as plt

N = 1024  # number of samples to simulate, choose any number you want
x = np.random.randn(N)  # Generate N samples of Gaussian noise (mean=0, variance=1)
plt.plot(x, '.-')  # Plot the noise samples
plt.show()

# Take FFT of the noise to see frequency domain representation
X = np.fft.fftshift(np.fft.fft(x))  # Compute FFT and shift zero frequency to center
X = X[N//2:]  # only look at positive frequencies. remember // is just an integer divide
plt.plot(np.real(X), '.-')  # Plot real part of FFT
plt.show()

# Generate complex Gaussian noise (incorrect power)
n = np.random.randn() + 1j * np.random.randn()  # Real part + imaginary part (power = 2)

# Calculate power of a signal
power = np.var(x)  # Variance equals power for zero-mean signals

# Generate complex Gaussian noise with unit power (power = 1)
n = (np.random.randn(N) + 1j*np.random.randn(N))/np.sqrt(2)  # AWGN with unity power

# Plot complex noise in time domain (real and imaginary parts)
n = (np.random.randn(N) + 1j*np.random.randn(N))/np.sqrt(2)  # Generate complex noise
plt.plot(np.real(n),'.-')  # Plot real portion
plt.plot(np.imag(n),'.-')  # Plot imaginary portion
plt.legend(['real','imag'])  # Add legend
plt.show()

# IQ plot of complex noise (constellation plot)
plt.plot(np.real(n),np.imag(n),'.')  # Plot I (real) vs Q (imaginary)
plt.grid(True, which='both')  # Add grid
plt.axis([-2, 2, -2, 2])  # Set axis limits
plt.show()