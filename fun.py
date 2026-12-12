
import streamlit as st
import streamlit.components.v1 as components
import json

st.set_page_config(
    page_title="Real-Time Function Generator",
    page_icon="〰️",
    layout="wide"
)

st.title("Real-Time Function Generator")
st.caption("Continuous Signal Generation & Oscilloscope Visualization")

# ---------------- SIDEBAR ----------------

st.sidebar.header("Signal Configuration")

waveform = st.sidebar.selectbox(
    "Waveform",
    ["Sine", "Square", "Triangle", "Sawtooth"]
)

frequency = st.sidebar.slider(
    "Frequency (Hz)",
    min_value=1,
    max_value=10000,
    value=1000
)

amplitude = st.sidebar.slider(
    "Amplitude (V)",
    min_value=0.1,
    max_value=20.0,
    value=5.0,
    step=0.1
)

offset = st.sidebar.slider(
    "DC Offset (V)",
    min_value=-10.0,
    max_value=10.0,
    value=0.0,
    step=0.1
)

phase = st.sidebar.slider(
    "Phase (degrees)",
    min_value=0,
    max_value=360,
    value=0
)

# ---------------- PARAMETERS ----------------

col1, col2, col3 = st.columns(3)

col1.metric("Frequency", f"{frequency} Hz")
col2.metric("Amplitude", f"{amplitude:.1f} V")
col3.metric("Vpp", f"{2 * amplitude:.1f} V")

st.divider()

st.subheader("Live Oscilloscope")

# ---------------- LIVE CANVAS ----------------

html = """
<!DOCTYPE html>
<html>
<head>
<style>
body {
    margin: 0;
    background: #0b1220;
    font-family: Arial, sans-serif;
}

canvas {
    width: 100%;
    height: 390px;
    display: block;
}
</style>
</head>

<body>

<canvas id="scope"></canvas>

<script>
const canvas = document.getElementById("scope");
const ctx = canvas.getContext("2d");

const waveform = __WAVE__;
const frequency = __FREQ__;
const amplitude = __AMP__;
const offset = __OFFSET__;
const phase = __PHASE__ * Math.PI / 180;

function resizeCanvas() {
    const rect = canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;

    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}

window.addEventListener("resize", resizeCanvas);
resizeCanvas();

function signal(t) {
    const theta = 2 * Math.PI * frequency * t + phase;

    switch (waveform) {
        case "Sine":
            return amplitude * Math.sin(theta);

        case "Square":
            return amplitude * Math.sin(theta) >= 0
                ? amplitude : -amplitude;

        case "Triangle":
            return amplitude * (2 / Math.PI) *
                Math.asin(Math.sin(theta));

        case "Sawtooth":
            return amplitude * 2 *
                ((theta / (2 * Math.PI) + 0.5) -
                Math.floor(theta / (2 * Math.PI) + 0.5));
    }
}

function draw() {
    const W = canvas.clientWidth;
    const H = canvas.clientHeight;

    ctx.clearRect(0, 0, W, H);

    // Grid
    ctx.strokeStyle = "#263449";
    ctx.lineWidth = 1;

    for (let x = 0; x <= W; x += W / 10) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, H);
        ctx.stroke();
    }

    for (let y = 0; y <= H; y += H / 8) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(W, y);
        ctx.stroke();
    }

    // Signal display
    const centerY = H / 2;
    const scale = H / 48;

    const timeWindow = 3 / frequency;
    const now = performance.now() / 1000;

    ctx.beginPath();
    ctx.strokeStyle = "#22d3ee";
    ctx.lineWidth = 2.5;

    for (let x = 0; x < W; x++) {

        const t = now - timeWindow +
                  (x / W) * timeWindow;

        const voltage = signal(t) + offset;

        const y = centerY - voltage * scale;

        if (x === 0) {
            ctx.moveTo(x, y);
        } else {
            ctx.lineTo(x, y);
        }
    }

    ctx.stroke();

    // Center axis
    ctx.strokeStyle = "#64748b";
    ctx.lineWidth = 1;

    ctx.beginPath();
    ctx.moveTo(0, centerY);
    ctx.lineTo(W, centerY);
    ctx.stroke();

    // Information
    ctx.fillStyle = "#94a3b8";
    ctx.font = "13px Arial";

    ctx.fillText(
        waveform + " | " + frequency + " Hz",
        12, 22
    );

    requestAnimationFrame(draw);
}

requestAnimationFrame(draw);
</script>

</body>
</html>
"""

html = (
    html
    .replace("__WAVE__", json.dumps(waveform))
    .replace("__FREQ__", str(frequency))
    .replace("__AMP__", str(amplitude))
    .replace("__OFFSET__", str(offset))
    .replace("__PHASE__", str(phase))
)

components.html(html, height=410, scrolling=False)

st.caption(
    "Continuous browser-side signal visualization. "
    "This is a software simulation, not a physical voltage output."
)
