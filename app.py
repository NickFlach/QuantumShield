import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import time
import pandas as pd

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
key using quantum entanglement, and detect any potential eavesdropper (Eve) using advanced
machine learning techniques.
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

# Attack strategy selection
attack_strategy = st.sidebar.selectbox(
    "Eavesdropping Strategy",
    ["intercept-resend", "entanglement", "photon-number-splitting", "trojan-horse", "adaptive"],
    help="Type of attack strategy used by Eve"
)

# Advanced detection methods
st.sidebar.header("Detection System")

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
    [
        "Threshold-based", 
        "ML-based (Logistic Regression)",
        "AI-ensemble",
        "Quantum-fingerprinting",
        "All Methods (Maximum Security)"
    ],
    help="Method used to detect potential eavesdropping"
)

advanced_features = st.sidebar.checkbox(
    "Enable Advanced Detection Features", 
    value=True,
    help="Enable pattern recognition and behavioral analysis"
)

# Main simulation section
col1, col2 = st.columns([1, 1])

with col1:
    st.header("Bell State Generation")
    st.markdown("Creating entangled qubit pairs in the Bell state:")
    
    # Display the quantum circuit for Bell state generation
    circuit_image = visualize_quantum_circuit()
    st.image(circuit_image, use_container_width=True)
    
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
    
    # Add attack strategy description
    if attack_strategy == "intercept-resend":
        st.info("""
        **Intercept-Resend Attack:**
        The most basic quantum attack where Eve measures qubits in transit and sends new ones to Bob.
        This introduces a 25% error rate when Alice and Bob use the same basis, making it relatively
        easy to detect with basic error rate analysis.
        """)
    elif attack_strategy == "entanglement":
        st.info("""
        **Entanglement Attack:**
        A more sophisticated attack where Eve creates her own entangled pairs, sending one qubit
        to Bob while keeping the other. This creates a more subtle error pattern and requires
        advanced detection methods like timing analysis and quantum fingerprinting.
        """)
    elif attack_strategy == "photon-number-splitting":
        st.info("""
        **Photon Number Splitting Attack:**
        A sophisticated attack targeting multi-photon pulses. Eve extracts one photon from
        each pulse containing multiple photons, allowing her to measure it without disturbing
        the remaining photons sent to Bob. This produces a lower error rate, making it harder to detect.
        """)
    elif attack_strategy == "trojan-horse":
        st.info("""
        **Trojan Horse Attack:**
        A hardware-based attack where Eve probes Bob's quantum equipment, introducing a distinct
        error pattern different from other attacks. Detection requires specialized monitoring
        of equipment behavior and timing analysis.
        """)
    elif attack_strategy == "adaptive":
        st.info("""
        **Adaptive Attack:**
        The most sophisticated attack where Eve adapts her strategy based on observed patterns.
        She attempts to predict Alice and Bob's basis choices with better-than-random accuracy.
        Detection requires advanced AI ensemble methods and pattern recognition algorithms.
        """)

# Start simulation button
if st.button("Run QKD Simulation", type="primary"):
    with st.spinner("Running quantum simulation..."):
        # Initialize progress
        progress_bar = st.progress(0)
        
        # Initialize the protocol
        qkd = QKDProtocol(num_qubits)
        eve = Eavesdropper(intercept_rate=eavesdropping_percentage/100, strategy=attack_strategy)
        
        # Initialize the chosen detection method
        if detection_method == "All Methods (Maximum Security)":
            selected_method = "Threshold-based, ML-based, AI-ensemble, Quantum-fingerprinting, Timing-analysis"
        else:
            selected_method = detection_method
        
        detector = IntrusionDetector(method=selected_method, threshold=error_threshold/100, advanced_features=advanced_features)
        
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
            attack_info = eve.get_interception_data()
            
            st.warning(f"⚠️ Eve intercepted {len(intercepted_indices)} qubit pairs ({eavesdropping_percentage}%) using {attack_strategy} strategy")
            
            # Display attack sophistication level
            sophistication = attack_info.get("sophistication", 1.0)
            st.progress(min(sophistication / 4.0, 1.0), f"Attack sophistication level: {sophistication:.1f}/4.0")
            
            # Show sample of intercepted qubits
            if len(intercepted_indices) > 0:
                sample_size = min(5, len(intercepted_indices))
                sample_indices = intercepted_indices[:sample_size]
                
                # Prepare sample data
                sample_data = {
                    "Qubit Index": sample_indices,
                    "Eve's Basis": [attack_info["eve_bases"][i] for i in range(sample_size)],
                    "Eve's Result": [attack_info["measurement_results"][i] for i in range(sample_size)]
                }
                
                st.markdown("**Sample of Eve's intercepted qubits:**")
                st.dataframe(pd.DataFrame(sample_data))
        else:
            st.success("✅ No eavesdropping in this simulation")
        
        # Step 4: Quantum measurements
        progress_bar.progress(60)
        st.subheader("Step 4: Performing Quantum Measurements")
        
        # Define intercepted indices variable if not defined yet
        if eavesdropping_percentage == 0:
            intercepted_indices = []
            
        qkd.perform_measurements(eve_intercepts=intercepted_indices if eavesdropping_percentage > 0 else None)
        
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
        
        # Theoretical error rate if Eve is present
        if eavesdropping_percentage > 0:
            theoretical_error = eve.calculate_theoretical_error_rate(qkd.alice_bases, qkd.bob_bases)
            st.info(f"Theoretical error rate from this attack: {theoretical_error*100:.2f}%")
        
        # Visualize error rate
        fig_error = plot_error_rate(error_rate, error_threshold/100)
        st.pyplot(fig_error)
        
        # Prepare additional data for advanced detection
        additional_data = {}
        if eavesdropping_percentage > 0:
            additional_data["attack_signature"] = eve.get_interception_data().get("attack_signature", {})
            additional_data["error_pattern"] = [
                qkd.alice_results[i] != qkd.bob_results[i] for i in matching_bases[:50]
            ]
        
        # Perform intrusion detection with additional data
        intrusion_detected = detector.detect_intrusion(error_rate, additional_data)
        
        # Display detection confidence
        detection_confidence = detector.get_detection_confidence(error_rate, additional_data)
        
        # Display confidence meter
        confidence_color = "red" if detection_confidence > 0.7 else "orange" if detection_confidence > 0.4 else "green"
        st.markdown(f"**Detection confidence:** {detection_confidence*100:.1f}%")
        st.progress(detection_confidence, f"Confidence level: {detection_confidence*100:.1f}%")
        
        # Identify attack type if intrusion detected
        if intrusion_detected and detection_method == "All Methods (Maximum Security)":
            detected_attack = detector.identify_attack_type(error_rate, additional_data)
            if detected_attack:
                st.markdown(f"**Detected attack type:** {detected_attack}")
                
                # Show if the detected attack matches the actual attack
                if eavesdropping_percentage > 0:
                    if detected_attack == attack_strategy:
                        st.success("✅ Attack correctly identified!")
                    else:
                        st.warning(f"⚠️ Attack misidentified. Actual: {attack_strategy}")
        
        # Step 7: Final key extraction or security alarm
        progress_bar.progress(90)
        st.subheader("Step 7: Final Key Extraction")
        
        if intrusion_detected:
            st.error("🚨 SECURITY ALERT: Potential eavesdropping detected! Key exchange aborted.")
            st.markdown(f"Measured error rate: {error_rate*100:.2f}% with detection confidence of {detection_confidence*100:.1f}%")
            
            # Show comparison between Alice and Bob's bits to visualize errors
            st.markdown("**Error visualization - differences between Alice and Bob's bits:**")
            comparison_fig = plot_key_comparison(qkd.alice_results, qkd.bob_results, matching_bases)
            st.pyplot(comparison_fig)
            
            # Show detailed detection information
            if detection_method == "All Methods (Maximum Security)" and advanced_features:
                st.markdown("**Detailed detection analysis:**")
                detection_details = detector.get_detection_details()
                
                # Display which detectors were triggered
                st.markdown("**Detection methods triggered:**")
                for detector_info in detection_details.get("detectors", []):
                    name = detector_info.get("name", "Unknown")
                    sensitivity = detector_info.get("sensitivity", 0)
                    best_for = ", ".join(detector_info.get("best_for", ["Unknown"]))
                    
                    st.markdown(f"- **{name}** (Sensitivity: {sensitivity*100:.0f}%, Best for: {best_for})")
                
                # Display confidence scores from different methods
                confidence_data = []
                for method, score in detection_details.get("confidence_scores", {}).items():
                    confidence_data.append({"Method": method, "Confidence": f"{score*100:.1f}%"})
                
                if confidence_data:
                    st.dataframe(pd.DataFrame(confidence_data))
            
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

# Create two columns for the science explanation
sci_col1, sci_col2 = st.columns([1, 1])

with sci_col1:
    st.subheader("Quantum Key Distribution")
    st.markdown("""
    QKD uses quantum mechanics principles to establish a secure communication channel between two parties.
    The security of QKD is based on the fundamental properties of quantum mechanics:

    1. **Quantum Superposition**: Qubits can exist in multiple states simultaneously
    2. **Quantum Entanglement**: Entangled particles share correlated properties
    3. **No-Cloning Theorem**: Quantum information cannot be perfectly copied
    4. **Measurement Effect**: Measuring a quantum system disturbs it
    """)

with sci_col2:
    st.subheader("Advanced Eavesdropping Detection")
    st.markdown("""
    Any attempt by an eavesdropper to intercept the quantum channel will introduce disturbances. 
    This is a direct consequence of quantum mechanics - Eve cannot measure the qubits without disturbing their states.

    Our advanced AI detection system uses multiple approaches:
    
    1. **Error Pattern Analysis**: Examines statistical patterns in the errors
    2. **Quantum Fingerprinting**: Detects unique signatures of different attack types
    3. **Machine Learning Ensemble**: Combines multiple AI models for higher accuracy
    4. **Temporal Analysis**: Looks for timing anomalies indicative of attacks
    5. **Behavioral Pattern Recognition**: Identifies sophisticated adaptive attacks
    """)

st.markdown("---")
st.header("Attack Strategies and Detection Methods")

# Create a dataframe to show attack types and their characteristics
attack_data = {
    "Attack Type": [
        "Intercept-Resend",
        "Entanglement",
        "Photon-Number-Splitting",
        "Trojan Horse",
        "Adaptive"
    ],
    "Sophistication": [
        "Low (1.0/4.0)",
        "High (3.0/4.0)",
        "Medium (2.5/4.0)",
        "Medium (2.0/4.0)",
        "Very High (4.0/4.0)"
    ],
    "Error Rate": [
        "High (~25%)",
        "Medium (~20%)",
        "Low (~15%)",
        "Medium (~18%)",
        "Medium-High (~22%)"
    ],
    "Best Detection Methods": [
        "Basic Threshold",
        "Quantum Fingerprinting, AI Ensemble",
        "Quantum Fingerprinting",
        "Timing Analysis, Equipment Monitoring",
        "AI Ensemble, Pattern Recognition"
    ]
}

attack_df = pd.DataFrame(attack_data)
st.dataframe(attack_df)

st.markdown("""
### Real-World Implications

Quantum Key Distribution offers a theoretical method for secure communication that is resistant to
computational attacks, including those from quantum computers. However, practical QKD systems
can be vulnerable to various side-channel attacks targeting implementation flaws rather than 
the underlying quantum mechanics.

The advanced detection methods demonstrated in this simulation would be critical components
of any real-world quantum cryptography system, helping to identify and mitigate sophisticated
eavesdropping attempts.
""")
