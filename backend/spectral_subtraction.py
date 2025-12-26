"""
Spectral Subtraction Module
Implements three variants of spectral subtraction algorithm
"""

import numpy as np
from typing import Tuple
from .audio_processing import AudioProcessor
from .noise_estimation import NoiseEstimator


class SpectralSubtraction:
    """Main spectral subtraction algorithm implementation"""
    
    def __init__(self, frame_size: int = 160, overlap: float = 0.5, 
                 num_noise_frames: int = 5):
        """
        Initialize spectral subtraction processor
        
        Args:
            frame_size: Number of samples per frame (default: 160)
            overlap: Overlap percentage (default: 0.5 for 50%)
            num_noise_frames: Number of frames for noise estimation (default: 5)
        """
        self.audio_processor = AudioProcessor(frame_size, overlap)
        self.noise_estimator = NoiseEstimator(num_noise_frames)
        self.frame_size = frame_size
        self.overlap = overlap
    
    def process(self, noisy_signal: np.ndarray, algorithm: str = 'ss-h') -> np.ndarray:
        """
        Process noisy signal using spectral subtraction
        
        Args:
            noisy_signal: Noisy audio signal
            algorithm: Algorithm variant ('ss', 'ss-h', 'ss-p')
        
        Returns:
            enhanced_signal: Enhanced audio signal
        """
        original_length = len(noisy_signal)
        
        # Step 1: Frame segmentation
        frames = self.audio_processor.frame_signal(noisy_signal)
        
        # Step 2: Apply windowing
        windowed_frames = self.audio_processor.apply_window(frames)
        
        # Step 3: FFT transformation
        magnitude_spectrum, phase_spectrum = self.audio_processor.compute_fft(windowed_frames)
        
        # Step 4: Noise estimation (from first N frames)
        noise_spectrum = self.noise_estimator.estimate_noise(magnitude_spectrum)
        
        # Step 5: Spectral subtraction
        enhanced_magnitude = self._spectral_subtract(
            magnitude_spectrum, noise_spectrum, algorithm
        )
        
        # Step 6: IFFT transformation
        enhanced_frames = self.audio_processor.compute_ifft(
            enhanced_magnitude, phase_spectrum
        )
        
        # Step 7: Apply window again for reconstruction
        enhanced_frames = self.audio_processor.apply_window(enhanced_frames)
        
        # Step 8: Overlap-add reconstruction
        enhanced_signal = self.audio_processor.overlap_add(enhanced_frames, original_length)
        
        return enhanced_signal
    
    def _spectral_subtract(self, magnitude_spectrum: np.ndarray, 
                          noise_spectrum: np.ndarray, 
                          algorithm: str) -> np.ndarray:
        """
        Apply spectral subtraction based on selected algorithm
        
        Args:
            magnitude_spectrum: Magnitude spectrum of noisy signal
            noise_spectrum: Estimated noise magnitude spectrum
            algorithm: Algorithm variant ('ss', 'ss-h', 'ss-p')
        
        Returns:
            enhanced_magnitude: Enhanced magnitude spectrum
        """
        if algorithm == 'ss':
            # Basic Spectral Subtraction
            # Y[k] = |X[k]| - |D[k]|
            enhanced_magnitude = magnitude_spectrum - noise_spectrum
        
        elif algorithm == 'ss-h':
            # Half-Wave Rectification
            # Y[k] = max(|X[k]| - |D[k]|, 0)
            enhanced_magnitude = np.maximum(
                magnitude_spectrum - noise_spectrum, 0
            )
        
        elif algorithm == 'ss-p':
            # Power Spectral Subtraction
            # Y[k] = max(|X[k]|² - |D[k]|², 0)
            signal_power = magnitude_spectrum ** 2
            noise_power = noise_spectrum ** 2
            enhanced_power = np.maximum(signal_power - noise_power, 0)
            enhanced_magnitude = np.sqrt(enhanced_power)
        
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}. Use 'ss', 'ss-h', or 'ss-p'")
        
        return enhanced_magnitude
    

