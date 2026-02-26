"""
RTL-SDR Python API - Simple Simulation
Study these to understand the basic algorithms

==============================================================================
WHAT THIS CODE DOES:
==============================================================================
Simulates an RTL-SDR without hardware so you can learn the API.

RTL-SDR OVERVIEW:
- Cheapest SDR ($30)
- RECEIVE ONLY (no transmit)
- 50 MHz - 1.7 GHz range
- Up to 2.4 MHz bandwidth
- 8-bit ADC (lower quality than USRP/BladeRF)
- Great for learning!

MAIN CONCEPTS:
1. SETUP - Set sample rate, frequency, gain (manual or auto)
2. READ - Call read_samples() to get data (ONE function call!)
3. THROW AWAY - First 2048 samples are transients (junk)
4. CLOSE - Always call sdr.close() when done

ALGORITHM PATTERN:
  Configure SDR → Read samples → Process → Close

KEY DIFFERENCES FROM USRP/BLADERF:
- Much simpler API (just call read_samples!)
- No streaming loops needed
- Returns floats -1 to +1 (already scaled)
- Always 8-bit data (lower quality)
- Receive only (no transmit)

==============================================================================
"""

import numpy as np
import matplotlib.pyplot as plt

# ============================================================================
# SIMULATED RTL-SDR CLASS
# ============================================================================
"""
This simulates the RtlSdr() object.
In real code: from rtlsdr import RtlSdr; sdr = RtlSdr()
"""


class SimulatedRtlSdr:
    """Simulates an RTL-SDR dongle"""

    def __init__(self):
        print("Found Rafael Micro R820T tuner")

        # Default settings
        self.sample_rate = 2.048e6  # Hz
        self.center_freq = 100e6  # Hz
        self.freq_correction = 0  # PPM
        self._gain = 'auto'

        # Valid gain values for R820T (typical)
        self.valid_gains_db = [0.0, 0.9, 1.4, 2.7, 3.7, 7.7, 8.7, 12.5,
                               14.4, 15.7, 16.6, 19.7, 20.7, 22.9, 25.4,
                               28.0, 29.7, 32.8, 33.8, 36.4, 37.2, 38.6,
                               40.2, 42.1, 43.4, 43.9, 44.5, 48.0, 49.6]

        print("RTL-SDR initialized")

    @property
    def gain(self):
        """Get current gain"""
        return self._gain

    @gain.setter
    def gain(self, value):
        """
        Set gain

        OPTIONS:
        'auto' = Automatic Gain Control (AGC)
        number = Manual gain in dB

        If you set a gain not in valid_gains_db, it picks closest value.
        """
        if value == 'auto':
            self._gain = 'auto'
            print("Gain mode: AUTO")
        else:
            # Find closest valid gain
            closest = min(self.valid_gains_db, key=lambda x: abs(x - value))
            self._gain = closest
            print(f"Gain set to: {closest} dB")

    def read_samples(self, num_samples):
        """
        Read IQ samples from RTL-SDR

        THIS IS THE MAIN FUNCTION!
        Just call this and you get your samples.

        Returns: numpy array of complex samples (already scaled -1 to +1)

        IMPORTANT:
        - First ~2048 samples are transients (throw them away!)
        - Samples are already floats from -1 to +1
        - No loop needed (unlike BladeRF)
        """
        # Generate simulated signal
        t = np.arange(num_samples) / self.sample_rate

        # 10 kHz tone
        signal_freq = 10e3

        # Amplitude depends on gain
        if self._gain == 'auto':
            amplitude = 0.5  # AGC tries to fill ADC
        else:
            amplitude = 0.3 * (self._gain / 40)

        signal = amplitude * np.exp(2j * np.pi * signal_freq * t)

        # Add noise (8-bit ADC has more noise than 12-bit)
        noise_level = 0.15 / (amplitude + 0.1)
        noise = noise_level * (np.random.randn(num_samples) +
                               1j * np.random.randn(num_samples))

        return signal + noise

    def close(self):
        """
        Close the RTL-SDR

        ALWAYS CALL THIS!
        Prevents RTL-SDR from glitching out and needing unplug/replug.
        """
        print("RTL-SDR closed")


# ============================================================================
# EXAMPLE 1: Basic Setup
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
Most basic RTL-SDR usage. Set parameters and read samples.

ALGORITHM:
1. Create RTL-SDR object
2. Set sample_rate (how fast to sample)
3. Set center_freq (what frequency to tune to)
4. Set freq_correction (PPM - parts per million offset)
5. Set gain (auto or manual)
6. Read samples
7. Close

PARAMETERS EXPLAINED:
- sample_rate: 2.048 MHz (common, in allowed range)
- center_freq: 100 MHz (FM radio band)
- freq_correction: 60 PPM (corrects cheap crystal oscillator error)
- gain: 'auto' = AGC adjusts automatically

PPM EXPLANATION:
RTL-SDR uses cheap crystals with frequency error.
If you're at 100 MHz and PPM = 25, it shifts by:
  100e6 / 1e6 * 25 = 2500 Hz
Usually not important unless you have very narrow signals.
"""

print("\n" + "=" * 70)
print("EXAMPLE 1: Basic Setup")
print("=" * 70)

sdr = SimulatedRtlSdr()

# Configure (4 main parameters)
sdr.sample_rate = 2.048e6  # Hz (2.048 MHz)
sdr.center_freq = 100e6  # Hz (100 MHz)
sdr.freq_correction = 60  # PPM
sdr.gain = 'auto'  # Automatic gain control

print(f"\nConfigured:")
print(f"  Sample rate: {sdr.sample_rate / 1e6:.3f} MHz")
print(f"  Center freq: {sdr.center_freq / 1e6:.1f} MHz")
print(f"  PPM correction: {sdr.freq_correction}")
print(f"  Gain mode: {sdr.gain}")

# Read samples (SUPER EASY - just one call!)
samples = sdr.read_samples(1024)

print(f"\nReceived {len(samples)} samples")
print(f"First 5 samples: {samples[:5]}")

# Always close!
sdr.close()

# ============================================================================
# EXAMPLE 2: Manual Gain and Plotting
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
Use manual gain instead of AGC, read more samples, plot them.

WHY MANUAL GAIN?
- Spectrum analyzer apps need constant gain
- See signals come and go (AGC would adjust and hide them)
- More control over receiver sensitivity

GAIN VALUES:
RTL-SDR doesn't support all gains. Use print(sdr.valid_gains_db)
to see allowed values. If you set 49.6 and closest is 49.6, it uses 49.6.

FIRST 2K SAMPLES:
The first ~2048 samples are TRANSIENTS (junk data from settling).
ALWAYS throw them away with: sdr.read_samples(2048)

ALGORITHM:
1. Configure SDR
2. Check valid gains
3. Set manual gain
4. Read 2048 samples and throw away (transients)
5. Read actual samples
6. Plot I and Q components
7. Close
"""

print("\n" + "=" * 70)
print("EXAMPLE 2: Manual Gain and Plotting")
print("=" * 70)

sdr = SimulatedRtlSdr()

sdr.sample_rate = 2.048e6
sdr.center_freq = 100e6
sdr.freq_correction = 60

# Check what gains are available
print(f"\nValid gains: {sdr.valid_gains_db}")

# Set manual gain
sdr.gain = 49.6  # Will pick 49.6 or closest
print(f"Current gain: {sdr.gain}")

# STEP 1: Throw away first 2048 samples (transients)
print("\nThrowing away first 2048 samples (transients)...")
_ = sdr.read_samples(2048)  # Don't save these

# STEP 2: Read actual samples
print("Reading 4096 samples...")
x = sdr.read_samples(4096)

sdr.close()

print(f"\nSample stats:")
print(f"  Min: {np.min(np.abs(x)):.3f}")
print(f"  Max: {np.max(np.abs(x)):.3f}")
print(f"  Mean: {np.mean(np.abs(x)):.3f}")

# Plot I and Q
plt.figure(figsize=(12, 4))

plt.subplot(1, 2, 1)
plt.plot(x.real, 'b-', linewidth=0.5)
plt.plot(x.imag, 'r-', linewidth=0.5)
plt.legend(["I (Real)", "Q (Imaginary)"])
plt.title("IQ Samples")
plt.xlabel("Sample")
plt.ylabel("Amplitude")
plt.grid(True, alpha=0.3)

plt.subplot(1, 2, 2)
plt.plot(np.abs(x), 'g-', linewidth=0.5)
plt.title("Magnitude")
plt.xlabel("Sample")
plt.ylabel("Amplitude")
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('/home/claude/rtlsdr_iq.png', dpi=150, bbox_inches='tight')
print("\n✓ Saved: rtlsdr_iq.png\n")
plt.close()

# ============================================================================
# EXAMPLE 3: Spectrogram (Waterfall)
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
Create a spectrogram (waterfall plot) of the FM radio band.

WHAT IS A SPECTROGRAM?
- Time on Y-axis
- Frequency on X-axis  
- Color = signal power
- Shows how spectrum changes over time

ALGORITHM:
1. Configure SDR for 2.4 MHz sample rate
2. Throw away first 2048 samples
3. Read enough samples for spectrogram (fft_size * num_rows)
4. Loop through data:
   - Take fft_size samples
   - Compute FFT (converts time → frequency)
   - Convert to dB (log scale for power)
   - Store in spectrogram row
5. Plot as image with correct frequency/time labels

FFT SIZE:
512 samples = frequency resolution of sample_rate/512
Smaller FFT = better time resolution, worse frequency resolution
Larger FFT = worse time resolution, better frequency resolution

WHY 2.4 MHz SAMPLE RATE?
- Covers wide frequency range (2.4 MHz of spectrum)
- Good for seeing multiple FM stations at once
- Close to max rate RTL-SDR can handle
"""

print("=" * 70)
print("EXAMPLE 3: Spectrogram (FM Radio Band)")
print("=" * 70)

sdr = SimulatedRtlSdr()

# Configure for wider bandwidth
sdr.sample_rate = 2.4e6  # 2.4 MHz bandwidth
sdr.center_freq = 100e6  # 100 MHz center
sdr.freq_correction = 60
sdr.gain = 49.6

print(f"\nConfigured:")
print(f"  Sample rate: {sdr.sample_rate / 1e6:.1f} MHz")
print(f"  Center freq: {sdr.center_freq / 1e6:.1f} MHz")
print(
    f"  Frequency range: {(sdr.center_freq - sdr.sample_rate / 2) / 1e6:.1f} - {(sdr.center_freq + sdr.sample_rate / 2) / 1e6:.1f} MHz")

# STEP 1: Throw away transients
print("\nThrowing away transients...")
_ = sdr.read_samples(2048)

# STEP 2: Read samples for spectrogram
fft_size = 512
num_rows = 500
total_samples = fft_size * num_rows

print(f"Reading {total_samples} samples...")
x = sdr.read_samples(total_samples)

sdr.close()

# STEP 3: Create spectrogram
print("Creating spectrogram...")
spectrogram = np.zeros((num_rows, fft_size))

for i in range(num_rows):
    # Get this row's samples
    row_samples = x[i * fft_size:(i + 1) * fft_size]

    # Compute FFT and shift so DC is in center
    fft = np.fft.fftshift(np.fft.fft(row_samples))

    # Convert to power in dB
    spectrogram[i, :] = 10 * np.log10(np.abs(fft) ** 2 + 1e-10)

    if (i + 1) % 100 == 0:
        print(f"  Processed {i + 1}/{num_rows} rows")

# STEP 4: Plot with correct frequency/time axes
plt.figure(figsize=(12, 6))

# Calculate extent for proper axis labels
extent = [
    (sdr.center_freq - sdr.sample_rate / 2) / 1e6,  # Left freq (MHz)
    (sdr.center_freq + sdr.sample_rate / 2) / 1e6,  # Right freq (MHz)
    len(x) / sdr.sample_rate,  # Bottom time (s)
    0  # Top time (s)
]

plt.imshow(spectrogram, aspect='auto', extent=extent, cmap='viridis')
plt.colorbar(label='Power (dB)')
plt.xlabel("Frequency (MHz)")
plt.ylabel("Time (s)")
plt.title("RTL-SDR Spectrogram (FM Radio Band)")
plt.savefig('/home/claude/rtlsdr_spectrogram.png', dpi=150, bbox_inches='tight')
print("\n✓ Saved: rtlsdr_spectrogram.png\n")
plt.close()

# ============================================================================
# EXAMPLE 4: Sample Rate Limits
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
RTL-SDR has restrictions on sample rate.

ALLOWED RANGES:
- 230 kHz to 300 kHz (low rate)
- 900 kHz to 3.2 MHz (high rate)

ANYTHING OUTSIDE THESE = ERROR

WHY THE LIMITS?
Hardware limitations of RTL2832U chip and USB bandwidth.

COMMON RATES:
- 1.024 MHz - Good for narrowband
- 2.048 MHz - Common default
- 2.4 MHz - Near maximum, might drop samples
- Above 2.4 MHz - May not get 100% of samples through USB

WHAT HAPPENS ABOVE 2.4 MHz?
You might see "dropped samples" or gaps in data.
Usually not a problem unless you need perfect capture.
"""

print("=" * 70)
print("EXAMPLE 4: Sample Rate Restrictions")
print("=" * 70)

sdr = SimulatedRtlSdr()

print("\nAllowed sample rate ranges:")
print("  Low:  230 kHz - 300 kHz")
print("  High: 900 kHz - 3.2 MHz")

print("\nCommon sample rates:")
rates = [1.024e6, 2.048e6, 2.4e6, 3.2e6]
for rate in rates:
    sdr.sample_rate = rate
    print(f"  {rate / 1e6:.3f} MHz - {'OK' if rate <= 2.4e6 else 'May drop samples'}")

print("\nNote: Rates above 2.4 MHz may not work reliably over USB")

sdr.close()

print("\n" + "=" * 70)
print("ALL EXAMPLES COMPLETE!")
print("=" * 70)
print("\nKey Takeaways:")
print("  1. RTL-SDR is SUPER SIMPLE - just read_samples()!")
print("  2. Always throw away first 2048 samples (transients)")
print("  3. Samples come as floats -1 to +1 (already scaled)")
print("  4. ALWAYS call sdr.close() when done")
print("  5. Use 'auto' gain for receiving, manual for spectrum analysis")
print("  6. Sample rate: 230-300 kHz or 900 kHz-3.2 MHz only")
print("  7. Cheapest SDR but 8-bit ADC (lower quality)")
print("  8. RECEIVE ONLY (no transmit)")
print("\nFiles created:")
print("  - rtlsdr_iq.png")
print("  - rtlsdr_spectrogram.png")