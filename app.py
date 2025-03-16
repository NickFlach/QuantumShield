import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import time

from quantum_utils import create_bell_pair, visualize_quantum_circuit
from qkd_protocol import QKDProtocol
from eavesdropper import Eavesdropper
from detection import IntrusionDetector
from visualization import (
    plot_quantum_states, 
    plot_measurement_bases, 
    plot_key_comparison, 
    plot_error_rate
)

# Set page configuration
st.set_page_config(
    page_title="AI-Powered Quantum Key Distribution",
    page_icon="🔐",
    layout="wide"
)

# Application title and description
st.title("🔐 AI-Powered Quantum Key Distribution Simulator")
st.markdown("""
This application demonstrates quantum key distribution (QKD) principles with AI-powered 
eavesdropping detection. It simulates how two parties (Alice and Bob) can establish a secure 
key using quantum entanglement, and detect any potential eavesdropper (Eve).
""")

# Sidebar for simulation parameters
st.sidebar.header("Simulation Parameters")

num_qubits = st.sidebar.slider(
    "Number of Qubit Pairs", 
    min_value=10, 
    max_value=500, 
    value=100,
    step=10,
    help="The number of entangled qubit pairs to generate"
)

eavesdropping_percentage = st.sidebar.slider(
    "Eavesdropping Percentage", 
    min_value=0.0, 
    max_value=100.0, 
    value=0.0,
    step=5.0,
    help="Percentage of qubits intercepted by Eve"
)

error_threshold = st.sidebar.slider(
    "Error Rate Threshold (%)", 
    min_value=5.0, 
    max_value=30.0, 
    value=15.0,
    step=1.0,
    help="Maximum acceptable error rate before raising an alarm"
)

detection_method = st.sidebar.selectbox(
    "Detection Method",
    ["Threshold-based", "ML-based (Logistic Regression)"],
    help="Method used to detect potential eavesdropping"
)

# Main simulation section
col1, col2 = st.columns([1, 1])

with col1:
    st.header("Bell State Generation")
    st.markdown("Creating entangled qubit pairs in the Bell state:")
    
    # Display the quantum circuit for Bell state generation
    circuit_image = visualize_quantum_circuit()
    st.image(circuit_image, use_column_width=True)
    
    st.markdown("""
    The circuit above creates an entangled Bell state between two qubits.
    This is the foundation of our QKD protocol, where measuring one qubit
    instantly determines the state of its entangled partner.
    """)

with col2:
    st.header("QKD Protocol Overview")
    st.markdown("""
    1. **Entanglement**: Alice generates entangled qubit pairs and sends one qubit from each pair to Bob
    2. **Measurement**: Alice and Bob independently choose random measurement bases
    3. **Basis Reconciliation**: They compare which bases they used (but not the results)
    4. **Key Extraction**: They keep only the bits where they used the same basis
    5. **Error Detection**: They check a subset of bits to detect potential eavesdropping
    6. **Final Key**: If no intrusion is detected, they use the remaining bits as their secret key
    """)

# Start simulation button
if st.button("Run QKD Simulation", type="primary"):
    with st.spinner("Running quantum simulation..."):
        # Initialize progress
        progress_bar = st.progress(0)
        
        # Initialize the protocol
        qkd = QKDProtocol(num_qubits)
        eve = Eavesdropper(intercept_rate=eavesdropping_percentage/100)
        
        # Step 1: Generate entangled qubit pairs
        progress_bar.progress(10)
        st.subheader("Step 1: Generating Entangled Qubit Pairs")
        qkd.generate_entangled_pairs()
        st.success(f"✅ Generated {num_qubits} entangled qubit pairs")
        
        # Step 2: Select random measurement bases
        progress_bar.progress(20)
        st.subheader("Step 2: Selecting Random Measurement Bases")
        qkd.select_random_bases()
        
        # Visualize the first few measurement bases
        fig_bases = plot_measurement_bases(qkd.alice_bases[:10], qkd.bob_bases[:10])
        st.pyplot(fig_bases)
        st.success("✅ Alice and Bob have selected their measurement bases")
        
        # Step 3: Eve's eavesdropping (if enabled)
        progress_bar.progress(40)
        st.subheader("Step 3: Potential Eavesdropping")
        
        if eavesdropping_percentage > 0:
            intercepted_indices = eve.intercept(qkd)
            st.warning(f"⚠️ Eve intercepted {len(intercepted_indices)} qubit pairs ({eavesdropping_percentage}%)")
        else:
            st.success("✅ No eavesdropping in this simulation")
        
        # Step 4: Quantum measurements
        progress_bar.progress(60)
        st.subheader("Step 4: Performing Quantum Measurements")
        qkd.perform_measurements()
        
        # Show measurement results
        st.markdown("**Sample of measurement results:**")
        results_df = qkd.get_measurement_results_sample(10)
        st.dataframe(results_df)
        st.success("✅ Alice and Bob have measured their qubits")
        
        # Step 5: Basis reconciliation
        progress_bar.progress(70)
        st.subheader("Step 5: Basis Reconciliation")
        matching_bases = qkd.reconcile_bases()
        matching_percentage = len(matching_bases) / num_qubits * 100
        
        st.markdown(f"Alice and Bob used the same basis in {len(matching_bases)} cases ({matching_percentage:.1f}%)")
        st.success("✅ Basis reconciliation complete")
        
        # Step 6: Error rate estimation and eavesdropping detection
        progress_bar.progress(80)
        st.subheader("Step 6: Error Detection and Analysis")
        
        error_sample, error_rate = qkd.estimate_error_rate()
        
        # Visualize error rate
        fig_error = plot_error_rate(error_rate, error_threshold)
        st.pyplot(fig_error)
        
        # Create and use the intrusion detector
        detector = IntrusionDetector(method=detection_method, threshold=error_threshold/100)
        intrusion_detected = detector.detect_intrusion(error_rate)
        
        # Step 7: Final key extraction or security alarm
        progress_bar.progress(90)
        st.subheader("Step 7: Final Key Extraction")
        
        if intrusion_detected:
            st.error("🚨 SECURITY ALERT: Potential eavesdropping detected! Key exchange aborted.")
            st.markdown(f"Measured error rate: {error_rate*100:.2f}% exceeds threshold of {error_threshold}%")
            
            # Show comparison between Alice and Bob's bits to visualize errors
            st.markdown("**Error visualization - differences between Alice and Bob's bits:**")
            comparison_fig = plot_key_comparison(qkd.alice_results, qkd.bob_results, matching_bases)
            st.pyplot(comparison_fig)
            
        else:
            final_key = qkd.extract_final_key()
            st.success(f"✅ Secure key successfully established ({len(final_key)} bits)")
            
            # Display part of the final key
            key_display_length = min(20, len(final_key))
            st.markdown(f"**First {key_display_length} bits of the final key:**")
            st.code(''.join(str(bit) for bit in final_key[:key_display_length]))
            
            # Visualize the final key as a bit pattern
            st.markdown("**Final key visualization:**")
            fig, ax = plt.subplots(figsize=(10, 2))
            ax.imshow([final_key], cmap='binary', aspect='auto')
            ax.set_yticks([])
            st.pyplot(fig)
        
        # Completion
        progress_bar.progress(100)
        st.balloons()

st.markdown("---")
st.header("The Science Behind QKD")
st.markdown("""
### Quantum Key Distribution
QKD uses quantum mechanics principles to establish a secure communication channel between two parties.
The security of QKD is based on the fundamental properties of quantum mechanics:

1. **Quantum Superposition**: Qubits can exist in multiple states simultaneously
2. **Quantum Entanglement**: Entangled particles share correlated properties
3. **No-Cloning Theorem**: Quantum information cannot be perfectly copied
4. **Measurement Effect**: Measuring a quantum system disturbs it

### Detecting Eavesdroppers
Any attempt by an eavesdropper to intercept the quantum channel will introduce disturbances. 
This is a direct consequence of quantum mechanics - Eve cannot measure the qubits without disturbing their states.
The AI detection system in this simulation analyzes the error patterns to determine if they're consistent with
normal noise or indicative of an eavesdropping attempt.
""")
