import numpy as np
import random

class Eavesdropper:
    """
    Simulates an eavesdropper (Eve) who attempts to intercept the quantum channel
    between Alice and Bob.
    """
    
    def __init__(self, intercept_rate=0.0):
        """
        Initialize the eavesdropper.
        
        Args:
            intercept_rate: Probability (0.0 to 1.0) of intercepting each qubit
        """
        self.intercept_rate = intercept_rate
        self.bases = ['Z', 'X']  # Eve's possible measurement bases
        self.intercept_indices = []
        self.measurement_results = []
        
    def intercept(self, qkd_protocol):
        """
        Simulates Eve's interception of qubits based on the intercept rate.
        
        Args:
            qkd_protocol: The QKD protocol object containing the qubit pairs
            
        Returns:
            List of indices where Eve intercepted qubits
        """
        # Determine which qubits to intercept
        num_qubits = qkd_protocol.num_qubits
        num_to_intercept = int(np.ceil(num_qubits * self.intercept_rate))
        
        # Randomly select indices to intercept
        self.intercept_indices = random.sample(range(num_qubits), num_to_intercept)
        
        # For each intercepted qubit, Eve chooses a random basis to measure
        self.eve_bases = [random.choice(self.bases) for _ in self.intercept_indices]
        
        # Simulate measurements (this is a simplified model)
        self.measurement_results = [
            random.randint(0, 1) for _ in self.intercept_indices
        ]
        
        return self.intercept_indices
    
    def get_interception_data(self):
        """
        Returns information about Eve's interception.
        
        Returns:
            Dictionary with interception data
        """
        return {
            "intercept_rate": self.intercept_rate,
            "intercept_indices": self.intercept_indices,
            "eve_bases": self.eve_bases,
            "measurement_results": self.measurement_results
        }
    
    def calculate_theoretical_error_rate(self, alice_bases, bob_bases):
        """
        Calculates the theoretical error rate that Eve's interception would cause.
        
        Args:
            alice_bases: List of Alice's measurement bases
            bob_bases: List of Bob's measurement bases
            
        Returns:
            Expected error rate
        """
        # When Eve measures in a different basis than Alice or Bob,
        # she introduces a 25% error rate for that qubit
        
        matching_bases = [
            i for i in self.intercept_indices 
            if alice_bases[i] == bob_bases[i]
        ]
        
        # Error occurs 1/4 of the time when Eve intercepts between Alice and Bob
        # using matching bases (due to quantum mechanics principles)
        theoretical_errors = len(matching_bases) * 0.25
        
        # Calculate error rate considering only where Alice and Bob used the same basis
        total_matching = sum(a == b for a, b in zip(alice_bases, bob_bases))
        
        if total_matching == 0:
            return 0
            
        return theoretical_errors / total_matching
