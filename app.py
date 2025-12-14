import streamlit as st
import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt

st.set_page_config(page_title="AI-Assisted Circuit Design", layout="centered")

st.title("⚡ AI-Assisted Circuit Design Advisor")
st.write("Design an RC Low-Pass Filter using goals, not guesswork.")

# ---------------------------
# USER INPUT
# ---------------------------
st.header("🔧 Design Requirements")

fc_target = st.number_input("Desired Cutoff Frequency (Hz)", value=1000.0)
vin = st.number_input("Input Voltage (V)", value=5.0)
p_max = st.number_input("Max Power Dissipation (W)", value=0.25)

# ---------------------------
# PHYSICS MODEL
# ---------------------------
def cutoff_frequency(R, C):
    return 1 / (2 * np.pi * R * C)

def power_dissipation(R, V):
    return V**2 / R

# ---------------------------
# OPTIMIZATION ENGINE
# ---------------------------
def loss(x):
    R, C = x
    fc = cutoff_frequency(R, C)
    power = power_dissipation(R, vin)

    penalty = 0
    if power > p_max:
        penalty += 1000 * (power - p_max)**2

    return (fc - fc_target)**2 + penalty

# ---------------------------
# RUN OPTIMIZATION
# ---------------------------
if st.button("🚀 Design Circuit"):
    initial_guess = [1000, 1e-7]  # 1kΩ, 0.1µF
    bounds = [(10, 1e6), (1e-12, 1e-3)]

    result = minimize(loss, initial_guess, bounds=bounds)

    R_opt, C_opt = result.x
    fc_opt = cutoff_frequency(R_opt, C_opt)
    p_opt = power_dissipation(R_opt, vin)

    st.success("✅ Optimal Design Found")

    st.subheader("📦 Suggested Components")
    st.write(f"**Resistor (R):** {R_opt:.2f} Ω")
    st.write(f"**Capacitor (C):** {C_opt*1e6:.3f} µF")

    st.subheader("📊 Performance")
    st.write(f"Cutoff Frequency: **{fc_opt:.1f} Hz**")
    st.write(f"Power Dissipation: **{p_opt:.3f} W**")

    f = np.logspace(1, 5, 500)
    gain = 1 / np.sqrt(1 + (f / fc_opt)**2)

    fig, ax = plt.subplots()
    ax.semilogx(f, gain)
    ax.axvline(fc_opt, linestyle="--")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Gain")
    ax.set_title("Frequency Response")

    st.pyplot(fig)

    st.subheader("🔍 Sensitivity Analysis")

    dR = R_opt * 0.05
    dC = C_opt * 0.05

    fc_R = cutoff_frequency(R_opt + dR, C_opt)
    fc_C = cutoff_frequency(R_opt, C_opt + dC)

    st.write(f"5% change in R → Cutoff = {fc_R:.1f} Hz")
    st.write(f"5% change in C → Cutoff = {fc_C:.1f} Hz")

    if abs(fc_C - fc_opt) > abs(fc_R - fc_opt):
        st.warning("⚠ Capacitor is more sensitive than resistor.")
    else:
        st.warning("⚠ Resistor is more sensitive than capacitor.")

