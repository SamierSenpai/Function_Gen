
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Python Function Generator",
    page_icon="〰️",
    layout="wide"
)

st.title("Python Function Generator")
st.caption("Interactive Signal Generation and Visualization")

# Sidebar settings
st.sidebar.header("Signal Configuration")

waveform = st.sidebar.selectbox(
    "Waveform",
    ["Sine", "Square", "Triangle", "Sawtooth"]
)

frequency = st.sidebar.number_input(
    "Frequency (Hz)",
    min_value=1.0,
    max_value=100000.0,
    value=1000.0,
    step=100.0
)

amplitude = st.sidebar.number_input(
    "Amplitude (V)",
    min_value=0.1,
    max_value=20.0,
    value=5.0,
    step=0.5
)

offset = st.sidebar.number_input(
    "DC Offset (V)",
    min_value=-20.0,
    max_value=20.0,
    value=0.0,
    step=0.5
)

phase = st.sidebar.slider(
    "Phase (degrees)",
    min_value=0,
    max_value=360,
    value=0
)

cycles = st.sidebar.slider(
    "Number of Cycles",
    min_value=1,
    max_value=10,
    value=3
)

# Signal generation
samples_per_cycle = 1000
total_samples = cycles * samples_per_cycle

t = np.linspace(
    0,
    cycles / frequency,
    total_samples,
    endpoint=False
)

theta = 2 * np.pi * frequency * t + np.deg2rad(phase)

if waveform == "Sine":
    signal = amplitude * np.sin(theta)

elif waveform == "Square":
    signal = amplitude * np.sign(np.sin(theta))

elif waveform == "Triangle":
    signal = amplitude * (2 / np.pi) * np.arcsin(np.sin(theta))

elif waveform == "Sawtooth":
    signal = amplitude * (2 * (theta / (2 * np.pi) -
                               np.floor(theta / (2 * np.pi) + 0.5)))

signal = signal + offset

# Display parameters
col1, col2, col3 = st.columns(3)

col1.metric("Frequency", f"{frequency:g} Hz")
col2.metric("Amplitude", f"{amplitude:g} V")
col3.metric("Peak-to-Peak", f"{2 * amplitude:g} V")

st.divider()

# Plot signal
st.subheader("Generated Signal")

fig, ax = plt.subplots(figsize=(12, 4))

ax.plot(t * 1000, signal, linewidth=1.5)

ax.set_title(f"{waveform} Waveform")
ax.set_xlabel("Time (ms)")
ax.set_ylabel("Voltage (V)")

ax.grid(True, alpha=0.3)
ax.set_xlim(0, cycles / frequency * 1000)

st.pyplot(fig)

plt.close(fig)

# Signal information
st.subheader("Signal Information")

st.write(f"**Waveform:** {waveform}")
st.write(f"**Sampling Rate:** {samples_per_cycle * frequency:g} Hz")
st.write(f"**Total Samples:** {total_samples}")
st.write(f"**Maximum Voltage:** {np.max(signal):.3f} V")
st.write(f"**Minimum Voltage:** {np.min(signal):.3f} V")

# Download generated signal
data = np.column_stack((t, signal))

csv_data = "Time(s),Voltage(V)\n"
csv_data += "\n".join(
    f"{time:.9e},{voltage:.6f}"
    for time, voltage in data
)

st.download_button(
    label="Download Signal (CSV)",
    data=csv_data,
    file_name="generated_signal.csv",
    mime="text/csv"
)
