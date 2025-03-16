import numpy as np
from sklearn.linear_model import LogisticRegression

class IntrusionDetector:
    """
    Implements algorithms to detect potential eavesdropping in QKD.
    """
    
    def __init__(self, method="Threshold-based", threshold=0.15):
        """
        Initialize the intrusion detector.
        
        Args:
            method: Detection method ("Threshold-based" or "ML-based")
            threshold: Error rate threshold for the threshold-based method
        """
        self.method = method
        self.threshold = threshold
        self.model = None
        
        # If using ML-based detection, initialize and train the model
        if "ML-based" in self.method:
            self._initialize_ml_model()
    
    def _initialize_ml_model(self):
        """
        Initializes and trains the machine learning model for eavesdropping detection.
        This model is trained on simulated data of error rates with and without eavesdropping.
        """
        # For the ML model, we'll use a simple logistic regression
        self.model = LogisticRegression(random_state=42)
        
        # Generate synthetic training data
        # Normal error rates: around 0-10%
        # Eavesdropping error rates: around 15-30%
        np.random.seed(42)
        
        # Generate error rates for normal operation
        normal_error_rates = np.random.normal(0.05, 0.03, 100)
        normal_error_rates = np.clip(normal_error_rates, 0, 0.15).reshape(-1, 1)
        normal_labels = np.zeros(100)
        
        # Generate error rates with eavesdropping
        eavesdropping_error_rates = np.random.normal(0.22, 0.05, 100)
        eavesdropping_error_rates = np.clip(eavesdropping_error_rates, 0.15, 0.5).reshape(-1, 1)
        eavesdropping_labels = np.ones(100)
        
        # Combine data
        X = np.vstack([normal_error_rates, eavesdropping_error_rates])
        y = np.hstack([normal_labels, eavesdropping_labels])
        
        # Train the model
        self.model.fit(X, y)
    
    def detect_intrusion(self, error_rate):
        """
        Detects potential intrusion (eavesdropping) based on the error rate.
        
        Args:
            error_rate: Observed error rate in the QKD protocol
            
        Returns:
            Boolean indicating whether intrusion was detected
        """
        if "ML-based" in self.method:
            # Use the ML model for prediction
            prediction = self.model.predict(np.array([[error_rate]]))[0]
            return prediction == 1
        else:
            # Use simple threshold-based detection
            return error_rate > self.threshold
    
    def get_detection_confidence(self, error_rate):
        """
        Returns the confidence level of the intrusion detection.
        
        Args:
            error_rate: Observed error rate in the QKD protocol
            
        Returns:
            Confidence score (0.0 to 1.0)
        """
        if "ML-based" in self.method and self.model:
            # For ML model, use the probability prediction
            return self.model.predict_proba(np.array([[error_rate]]))[0][1]
        else:
            # For threshold method, scale the confidence based on how far above threshold
            if error_rate <= self.threshold:
                return 0.0
            else:
                # Scale to 0.5-1.0 range based on how much it exceeds threshold
                # Max considered error is threshold + 0.15
                max_error = min(self.threshold + 0.15, 1.0)
                range_size = max_error - self.threshold
                normalized = min((error_rate - self.threshold) / range_size, 1.0)
                return 0.5 + (normalized * 0.5)
