"""
USRP Simulated Examples - Short & Simple
Study these to understand the basic algorithms

==============================================================================
WHAT THIS CODE DOES:
==============================================================================
Simulates a USRP (Software Defined Radio) without hardware so you can learn
the programming patterns and algorithms.

MAIN CONCEPTS:
1. RECEIVING - Get radio signals as complex IQ samples (I=real, Q=imaginary)
2. TRANSMITTING - Send your own signals through the radio
3. STREAMING - Receive/transmit data continuously in chunks
4. GAIN - Control signal amplification (higher gain = stronger but noisier)
5. CHANNELS - Select which antenna port to use (RF:A or RF:B)
6. SYNCHRONIZATION - Lock multiple radios together with 10 MHz + PPS

ALGORITHM PATTERN:
  Configure USRP → Set parameters → Start stream → Get/Send data → Stop

==============================================================================
"""

import numpy as np
import matplotlib.pyplot as plt

# ============================================================================
# SIMPLE SIMULATED USRP
# ============================================================================
"""
This class simulates a USRP (Universal Software Radio Peripheral).
It mimics the behavior of the real uhd.usrp.MultiUSRP() class.

WHAT IT DOES:
- Stores radio configuration (frequency, gain, sample rate, etc.)
- Generates fake signals that look like real received data
- Prints what's happening so you can follow along
- Helps you learn the API without needing hardware

REAL USRP vs SIMULATION:
Real: import uhd; usrp = uhd.usrp.MultiUSRP()
Sim:  usrp = SimpleUSRP()

The function names and parameters are the same!
"""


class SimpleUSRP:
    """Basic USRP simulation"""

    def __init__(self):
        # Radio state - these store current settings
        self.rx_rate = 1e6  # Sample rate (samples/second)
        self.rx_freq = 100e6  # Center frequency (Hz)
        self.rx_gain = 50  # Gain (dB)
        print("USRP initialized")

    def set_rx_rate(self, rate, channel=0):
        """
        Set the receive sample rate
        rate: samples per second (Hz)
        channel: which RF port (0 = first port)

        Example: 1e6 = 1 million samples/sec = 1 MHz bandwidth
        """
        self.rx_rate = rate
        print(f"RX rate: {rate / 1e6:.1f} MHz")

    def set_rx_freq(self, freq, channel=0):
        """
        Tune to a specific frequency
        freq: center frequency in Hz

        Example: 100e6 = 100 MHz
        This is what frequency the radio "listens" to
        """
        self.rx_freq = freq
        print(f"RX freq: {freq / 1e6:.1f} MHz")

    def set_rx_gain(self, gain, channel=0):
        """
        Set receive gain (amplification)
        gain: 0 to 76 dB (for B210)

        Higher gain = more sensitive (can hear weaker signals)
        But also more noise!
        """
        self.rx_gain = gain
        print(f"RX gain: {gain} dB")

    def recv_num_samps(self, num_samps, freq, rate, channels, gain):
        """
        CONVENIENCE FUNCTION - Receive samples in one call

        This does everything:
        1. Tunes to frequency
        2. Sets sample rate
        3. Sets gain
        4. Receives samples
        5. Returns them as numpy array

        Returns: numpy array of complex samples (I + jQ)
        """
        self.set_rx_freq(freq)
        self.set_rx_rate(rate)
        self.set_rx_gain(gain)

        # Generate fake signal (signal + noise)
        t = np.arange(num_samps) / rate
        signal_freq = 10e3  # 10 kHz tone in baseband
        amplitude = 0.3 * (gain / 50)

        # Complex exponential = I + jQ representation
        signal = amplitude * np.exp(2j * np.pi * signal_freq * t)
        noise = 0.1 * (np.random.randn(num_samps) + 1j * np.random.randn(num_samps))

        return signal + noise

    def send_waveform(self, samples, duration, freq, rate, channels, gain):
        """
        CONVENIENCE FUNCTION - Transmit samples

        samples: numpy array of complex numbers to transmit
        duration: how long to transmit (seconds)
        freq: transmit frequency (Hz)
        rate: sample rate (Hz)
        channels: which RF port [0] or [1]
        gain: transmit power (dB) - START LOW!

        If duration > signal length, signal repeats automatically
        """
        print(f"Transmitting {len(samples)} samples")
        print(f"Frequency: {freq / 1e6:.1f} MHz")
        print(f"Duration: {duration} sec")
        print(f"Gain: {gain} dB")


# ============================================================================
# EXAMPLE 1: Basic Receive
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
This is the SIMPLEST way to receive radio signals.

ALGORITHM:
1. Initialize USRP object
2. Call recv_num_samps() with all parameters in one line
3. Get back complex samples as numpy array
4. Plot the results

PARAMETERS EXPLAINED:
- 10000 samples = how many data points to grab
- 100e6 Hz = tune to 100 MHz (center frequency)
- 1e6 Hz = sample rate (1 million samples per second = 1 MHz bandwidth)
- [0] = use channel 0 (first antenna port, RF:A on B210)
- 50 dB = gain (amplification - higher = more sensitive but more noise)

RESULT:
You get complex numbers where:
  - Real part (I) = In-phase component
  - Imaginary part (Q) = Quadrature component
  - Together they represent the radio signal
"""

print("\n" + "=" * 60)
print("EXAMPLE 1: Basic Receive")
print("=" * 60)

usrp = SimpleUSRP()

# Receive samples - ONE LINE DOES IT ALL!
samples = usrp.recv_num_samps(
    10000,  # number of samples
    100e6,  # center frequency (Hz)
    1e6,  # sample rate (Hz)
    [0],  # channels
    50  # gain (dB)
)

print(f"\nReceived {len(samples)} samples")
print(f"First 5: {samples[:5]}")

# Plot
plt.figure(figsize=(12, 6))

plt.subplot(2, 2, 1)
plt.plot(np.real(samples[:500]))
plt.title('I (Real)')
plt.grid(True)

plt.subplot(2, 2, 2)
plt.plot(np.imag(samples[:500]))
plt.title('Q (Imaginary)')
plt.grid(True)

plt.subplot(2, 2, 3)
plt.plot(np.abs(samples[:500]))
plt.title('Magnitude')
plt.grid(True)

plt.subplot(2, 2, 4)
fft = np.fft.fftshift(np.fft.fft(samples))
freq = np.fft.fftshift(np.fft.fftfreq(len(samples), 1 / 1e6))
plt.plot(freq / 1e3, 20 * np.log10(np.abs(fft)))
plt.title('FFT')
plt.xlabel('Frequency (kHz)')
plt.ylabel('Power (dB)')
plt.grid(True)

plt.tight_layout()
plt.savefig('/home/claude/example1_receive.png', dpi=150)
print("Saved: example1_receive.png\n")
plt.close()

# ============================================================================
# EXAMPLE 2: Advanced Receive with Streaming
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
This shows HOW recv_num_samps() works under the hood.
Instead of one convenience function, you manually control the streaming.

WHY USE THIS METHOD?
- More control over the receive process
- Can receive indefinitely (not just a fixed number)
- Better for real-time applications
- Can check for errors during reception

ALGORITHM (STEP BY STEP):
1. Initialize USRP
2. Configure each parameter separately:
   - set_rx_rate() = how fast to sample
   - set_rx_freq() = what frequency to tune to
   - set_rx_gain() = amplification level
3. Set up streaming (happens once at start)
4. Start the stream
5. LOOP: Receive data in chunks (buffer = 1000 samples at a time)
   - Each call to recv() fills the buffer
   - Copy buffer data to our main array
6. Stop the stream when done

KEY CONCEPT - STREAMING:
Instead of getting all 10,000 samples at once, we get them in chunks of 1000.
This is like filling a bucket with a cup - more control but more work.

BUFFER SIZE:
The buffer is 2D: (num_channels, buffer_size)
  - Even for 1 channel, it's (1, 1000) not just (1000,)
  - This is because the API supports multiple channels
  - We extract channel 0 with: recv_buffer[0]
"""

print("=" * 60)
print("EXAMPLE 2: Advanced Streaming")
print("=" * 60)

usrp = SimpleUSRP()

# STEP 1: Configure parameters separately (more control)
num_samps = 10000
center_freq = 100e6
sample_rate = 1e6
gain = 50

usrp.set_rx_rate(sample_rate, 0)
usrp.set_rx_freq(center_freq, 0)
usrp.set_rx_gain(gain, 0)

# STEP 2: Simulate streaming in chunks
print("\nStreaming in chunks of 1000 samples...")
samples = np.zeros(num_samps, dtype=np.complex64)
recv_buffer_size = 1000

# STEP 3: Loop through and receive chunks
for i in range(num_samps // recv_buffer_size):
    # Simulate receiving a chunk (in real code, you'd call streamer.recv())
    t = np.arange(recv_buffer_size) / sample_rate + (i * recv_buffer_size / sample_rate)
    signal = 0.3 * np.exp(2j * np.pi * 10e3 * t)
    noise = 0.1 * (np.random.randn(recv_buffer_size) + 1j * np.random.randn(recv_buffer_size))

    # Copy this chunk into our main array
    samples[i * recv_buffer_size:(i + 1) * recv_buffer_size] = signal + noise

    if (i + 1) % 5 == 0:
        print(f"  Received {(i + 1) * recv_buffer_size}/{num_samps} samples")

print(f"\nTotal: {len(samples)} samples\n")

# ============================================================================
# EXAMPLE 3: Transmit
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
This shows how to TRANSMIT (send) signals from the USRP.

ALGORITHM:
1. Initialize USRP
2. Generate signal samples (YOUR data to transmit)
3. Call send_waveform() with signal and parameters
4. Radio transmits the signal

IMPORTANT - SIGNAL AMPLITUDE:
- Keep sample values between -1.0 and 1.0
- Start with LOW gain (10-20 dB) then increase
- Too much power can damage equipment or violate regulations!

SIGNAL GENERATION OPTIONS:
A. Random noise (what we use here) - for testing
B. Specific waveforms (QPSK, FSK, etc.) - for communications
C. Recorded signals - for replay attacks or testing

PARAMETERS:
- samples = your signal (complex numpy array)
- 10 seconds = how long to transmit
- 915 MHz = ISM band (unlicensed in many countries)
- 1 MS/s = sample rate
- 20 dB = transmit gain (START LOW!)

WHAT HAPPENS:
If your signal is shorter than the duration, it REPEATS automatically.
Example: 10,000 samples at 1 MS/s = 0.01 seconds
         But duration = 10 seconds
         So it repeats 1,000 times
"""

print("=" * 60)
print("EXAMPLE 3: Transmit Signal")
print("=" * 60)

usrp = SimpleUSRP()

# STEP 1: Create signal (random noise for this example)
num_samples = 10000
samples = 0.1 * np.random.randn(num_samples) + 0.1j * np.random.randn(num_samples)

# STEP 2: Transmit the signal
usrp.send_waveform(
    samples,  # signal to transmit
    10,  # duration (seconds)
    915e6,  # frequency (Hz) - 915 MHz ISM band
    1e6,  # sample rate (Hz)
    [0],  # channels
    20  # gain (dB) - START LOW THEN INCREASE!
)

# Plot transmitted signal
plt.figure(figsize=(12, 4))

plt.subplot(1, 3, 1)
plt.plot(np.real(samples[:200]), 'b.-', markersize=3)
plt.title('I Component')
plt.grid(True)

plt.subplot(1, 3, 2)
plt.plot(np.imag(samples[:200]), 'r.-', markersize=3)
plt.title('Q Component')
plt.grid(True)

plt.subplot(1, 3, 3)
plt.plot(np.abs(samples[:200]), 'g.-', markersize=3)
plt.title('Magnitude')
plt.grid(True)

plt.tight_layout()
plt.savefig('/home/claude/example3_transmit.png', dpi=150)
print("\nSaved: example3_transmit.png\n")
plt.close()

# ============================================================================
# EXAMPLE 4: Different Gain Settings
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
This compares receiving the SAME signal at DIFFERENT gain settings.

GAIN EXPLAINED:
- Gain = amplification in dB (decibels)
- Higher gain = more sensitive receiver
- Higher gain = signal gets stronger BUT noise also increases
- It's like turning up the volume - you hear more but also more static

TYPICAL GAIN RANGES (by USRP model):
- B200/B210: 0 to 76 dB
- X310: 0 to 31.5 dB
- N320: 0 to 60 dB

WHAT TO EXPECT:
As gain increases from 10 → 70 dB:
1. Signal power increases (gets stronger)
2. Noise floor rises (more noise)
3. SNR (Signal-to-Noise Ratio) may not improve much
4. You might saturate (clip) at very high gains

WHEN TO USE DIFFERENT GAINS:
- Low gain (10-30 dB): Strong nearby signals, prevent saturation
- Medium gain (30-50 dB): Normal operation
- High gain (50-76 dB): Weak/distant signals, need more sensitivity

ALGORITHM:
For each gain setting [10, 30, 50, 70]:
  1. Receive samples at that gain
  2. Calculate power
  3. Plot time and frequency domain
  4. Compare the results
"""

print("=" * 60)
print("EXAMPLE 4: Compare Different Gains")
print("=" * 60)

usrp = SimpleUSRP()

gains = [10, 30, 50, 70]
plt.figure(figsize=(12, 8))

for idx, gain in enumerate(gains):
    # Receive at this gain level
    samples = usrp.recv_num_samps(5000, 100e6, 1e6, [0], gain)

    # Calculate power (measure signal strength)
    power = np.mean(np.abs(samples) ** 2)
    print(f"Gain {gain:2d} dB -> Power: {power:.6f}")

    # Plot time domain (what signal looks like over time)
    plt.subplot(4, 2, 2 * idx + 1)
    plt.plot(np.real(samples[:500]))
    plt.title(f'Time Domain (Gain={gain} dB)')
    plt.ylabel('Amplitude')
    plt.grid(True)

    # Plot frequency domain (what frequencies are present)
    plt.subplot(4, 2, 2 * idx + 2)
    fft = np.fft.fftshift(np.fft.fft(samples))
    freq = np.fft.fftshift(np.fft.fftfreq(len(samples), 1 / 1e6))
    plt.plot(freq / 1e3, 20 * np.log10(np.abs(fft)))
    plt.title(f'Frequency Domain (Gain={gain} dB)')
    plt.ylabel('Power (dB)')
    plt.grid(True)

plt.tight_layout()
plt.savefig('/home/claude/example4_gains.png', dpi=150)
print("\nSaved: example4_gains.png\n")
plt.close()

# ============================================================================
# EXAMPLE 5: Channel Selection
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
This shows how to select which antenna port (channel) to use.

CHANNELS EXPLAINED:
Most USRPs have multiple RF ports:
- B210 has 2 RX and 2 TX ports
- Channel 0 = RF:A (first port)
- Channel 1 = RF:B (second port)

WHY MULTIPLE CHANNELS?
1. Receive two different frequencies (if daughterboards support it)
2. Diversity reception (combine signals for better quality)
3. MIMO (Multiple Input Multiple Output) - spatial multiplexing
4. Direction finding - figure out where signal is coming from

CHANNEL NUMBERING:
[0] = Use channel 0 only
[1] = Use channel 1 only
[0, 1] = Use both channels simultaneously

NOTE: Most USRPs share the Local Oscillator (LO) between channels,
      so you can't tune to different frequencies on each channel.

ANTENNA SELECTION:
Some USRPs also have an antenna switch:
- RX2 port (default for receive)
- TX/RX port (can be used for either)
You control this with set_rx_antenna('TX/RX', 0)
"""

print("=" * 60)
print("EXAMPLE 5: Channel Selection")
print("=" * 60)

usrp = SimpleUSRP()

# Receive on Channel 0 (RF:A port on B210)
print("\nChannel 0 (RF:A):")
samples_ch0 = usrp.recv_num_samps(1000, 100e6, 1e6, [0], 50)

# Receive on Channel 1 (RF:B port on B210)
print("\nChannel 1 (RF:B):")
samples_ch1 = usrp.recv_num_samps(1000, 100e6, 1e6, [1], 50)

print("\nDone!\n")

# ============================================================================
# EXAMPLE 6: External Sync Configuration
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
This configures the USRP to synchronize with external timing signals.

TWO TYPES OF SYNC:
1. 10 MHz Reference Clock - Frequency synchronization
2. PPS (Pulse Per Second) - Timing synchronization

WHY SYNC IS IMPORTANT:
Without sync: Each USRP has its own internal clock (slightly different)
With sync: All USRPs locked to the same reference (perfectly aligned)

USE CASES:
1. TDOA (Time Difference of Arrival) - Geolocation
   - Multiple receivers at different locations
   - Measure time differences to find transmitter location

2. MIMO (Multiple Input Multiple Output)
   - Multiple radios must be phase-coherent
   - Used in beamforming, spatial multiplexing

3. Phased Arrays
   - Multiple antennas working together
   - Must be precisely synchronized

4. Distributed Sensing
   - Network of sensors across large area
   - Need common time reference

10 MHz REFERENCE:
- Locks the USRP's Local Oscillator (LO)
- Ensures all radios tune to exactly the same frequency
- Without this, there's slight frequency drift

PPS (Pulse Per Second):
- One pulse every second (like GPS's 1 PPS signal)
- Synchronizes the sample clock timing
- Allows scheduled commands at precise times
- Can start multiple USRPs sampling at exact same instant

SOURCES:
External: External 10 MHz generator + PPS source
GPSDO: GPS Disciplined Oscillator (built into some USRPs)
        - Gets 10 MHz and PPS from GPS satellites
        - Very accurate, good for outdoor/mobile applications

ALGORITHM:
1. Set clock source (frequency reference)
2. Set time source (timing reference)
3. Wait for lock (confirm signals are present)
4. Optionally: Schedule commands at specific times
"""

print("=" * 60)
print("EXAMPLE 6: External Sync")
print("=" * 60)

usrp = SimpleUSRP()

print("\nConfiguring for external 10 MHz and PPS:")
# In real code you would do:
# usrp.set_clock_source("external")  # Lock to external 10 MHz
# usrp.set_time_source("external")   # Lock to external PPS
print("  Clock source: external")
print("  Time source: external")

print("\nThis enables:")
print("  - Frequency lock to 10 MHz reference")
print("  - Time sync to PPS (Pulse Per Second)")
print("  - Multiple USRP synchronization")
print("  - MIMO applications\n")

print("\n" + "=" * 60)
print("ALL EXAMPLES COMPLETE!")
print("=" * 60)
print("\nFiles created:")
print("  - example1_receive.png")
print("  - example3_transmit.png")
print("  - example4_gains.png")