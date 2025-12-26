"""
Noise Estimation Module
Handles noise estimation from initial frames of audio signal.
"""

import numpy as np
from typing import Optional


class NoiseEstimator:
    """
    Estimates noise characteristics from initial frames of audio signal.
    
    Assumes the first N frames contain only noise (silence period).
    """
    
    def __init__(self, num_noise_frames: int = 5):
        """
        Initialize noise estimator.
        
        Args:
            num_noise_frames: Number of initial frames to use for noise estimation
        """
        self.num_noise_frames = num_noise_frames
        self.noise_spectrum: Optional[np.ndarray] = None
    
    def estimate_noise(self, magnitude_spectrum: np.ndarray) -> np.ndarray:
        """
        Estimate noise spectrum from initial frames.
        
        Args:
            magnitude_spectrum: Magnitude spectrum of all frames (2D array)
        
        Returns:
            noise_spectrum: Estimated noise magnitude spectrum (1D array)
        """
        if magnitude_spectrum.shape[0] < self.num_noise_frames:
            noise_frames = magnitude_spectrum
        else:
            noise_frames = magnitude_spectrum[:self.num_noise_frames]
        
        self.noise_spectrum = np.mean(noise_frames, axis=0)
        return self.noise_spectrum
    
    def get_noise_spectrum(self) -> Optional[np.ndarray]:
        """
        Get the estimated noise spectrum.
        
        Returns:
            Estimated noise spectrum or None if not yet estimated
        """
        return self.noise_spectrum

