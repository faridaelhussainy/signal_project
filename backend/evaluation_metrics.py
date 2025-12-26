"""
Evaluation Metrics Module
Implements objective quality measures for speech enhancement
"""

import numpy as np
from scipy import linalg
from typing import Tuple, Optional


class EvaluationMetrics:
    """Calculate objective quality metrics for speech enhancement"""
    
    def __init__(self, sample_rate: int = 16000, lpc_order: int = 10):
        """
        Initialize evaluation metrics calculator
        
        Args:
            sample_rate: Audio sample rate
            lpc_order: Order of LPC analysis for LLR and ISD
        """
        self.sample_rate = sample_rate
        self.lpc_order = lpc_order
    
    def segmental_snr(self, clean_signal: np.ndarray, 
                     enhanced_signal: np.ndarray, 
                     frame_length: int = 160) -> Tuple[float, np.ndarray]:
        """
        Calculate Segmental Signal-to-Noise Ratio (SNRseg)
        
        Args:
            clean_signal: Original clean signal
            enhanced_signal: Enhanced signal
            frame_length: Length of each segment in samples
        
        Returns:
            mean_snr: Mean segmental SNR in dB
            snr_per_segment: SNR for each segment
        """
        # Ensure signals are same length
        min_length = min(len(clean_signal), len(enhanced_signal))
        clean = clean_signal[:min_length]
        enhanced = enhanced_signal[:min_length]
        
        # Calculate error signal
        error = clean - enhanced
        
        # Frame the signals
        num_frames = int(np.ceil(min_length / frame_length))
        snr_segments = []
        
        for i in range(num_frames):
            start = i * frame_length
            end = min(start + frame_length, min_length)
            
            clean_segment = clean[start:end]
            error_segment = error[start:end]
            
            # Calculate signal and error power
            signal_power = np.mean(clean_segment ** 2)
            error_power = np.mean(error_segment ** 2)
            
            # Avoid division by zero
            if error_power > 1e-10:
                snr_linear = signal_power / error_power
                snr_db = 10 * np.log10(snr_linear)
                # Clip to reasonable range
                snr_db = np.clip(snr_db, -10, 35)
            else:
                snr_db = 35  # Very high SNR
            
            snr_segments.append(snr_db)
        
        mean_snr = np.mean(snr_segments)
        return mean_snr, np.array(snr_segments)
    
    def log_likelihood_ratio(self, clean_signal: np.ndarray, 
                            enhanced_signal: np.ndarray) -> float:
        """
        Calculate Log-Likelihood Ratio (LLR)
        Measures spectral distance using LPC coefficients
        
        Args:
            clean_signal: Original clean signal
            enhanced_signal: Enhanced signal
        
        Returns:
            llr: Log-likelihood ratio
        """
        # Ensure signals are same length
        min_length = min(len(clean_signal), len(enhanced_signal))
        clean = clean_signal[:min_length]
        enhanced = enhanced_signal[:min_length]
        
        # Compute LPC coefficients for both signals
        clean_lpc = self._compute_lpc(clean)
        enhanced_lpc = self._compute_lpc(enhanced)
        
        if clean_lpc is None or enhanced_lpc is None:
            return float('inf')
        
        # Calculate LLR
        # LLR = log(a_enhanced^T * R_clean * a_enhanced / (a_clean^T * R_clean * a_clean))
        # where R is the autocorrelation matrix
        
        # Compute autocorrelation matrix for clean signal
        R_clean = self._autocorrelation_matrix(clean, self.lpc_order)
        
        # Calculate numerator: a_enhanced^T * R_clean * a_enhanced
        numerator = np.dot(enhanced_lpc, np.dot(R_clean, enhanced_lpc))
        
        # Calculate denominator: a_clean^T * R_clean * a_clean
        denominator = np.dot(clean_lpc, np.dot(R_clean, clean_lpc))
        
        if denominator <= 0:
            return float('inf')
        
        llr = np.log(numerator / denominator)
        return llr
    
    def itakura_saito_distance(self, clean_signal: np.ndarray, 
                               enhanced_signal: np.ndarray) -> float:
        """
        Calculate Itakura-Saito Distance (ISD)
        Measures spectral distance using LPC coefficients
        
        Args:
            clean_signal: Original clean signal
            enhanced_signal: Enhanced signal
        
        Returns:
            isd: Itakura-Saito distance
        """
        # Ensure signals are same length
        min_length = min(len(clean_signal), len(enhanced_signal))
        clean = clean_signal[:min_length]
        enhanced = enhanced_signal[:min_length]
        
        # Compute LPC coefficients and prediction error variances
        clean_lpc, clean_error = self._compute_lpc_with_error(clean)
        enhanced_lpc, enhanced_error = self._compute_lpc_with_error(enhanced)
        
        if clean_lpc is None or enhanced_lpc is None:
            return float('inf')
        
        # Compute autocorrelation matrix for clean signal
        R_clean = self._autocorrelation_matrix(clean, self.lpc_order)
        
        # Calculate ISD
        # ISD = (error_enhanced / error_clean) * (a_enhanced^T * R_clean * a_enhanced) - 1
        numerator = np.dot(enhanced_lpc, np.dot(R_clean, enhanced_lpc))
        
        if clean_error <= 0:
            return float('inf')
        
        isd = (enhanced_error / clean_error) * numerator - 1
        return isd
    
    def _compute_lpc(self, signal: np.ndarray) -> Optional[np.ndarray]:
        """Compute LPC coefficients using Levinson-Durbin algorithm"""
        try:
            # Compute autocorrelation
            autocorr = np.correlate(signal, signal, mode='full')
            autocorr = autocorr[len(autocorr)//2:]
            
            if len(autocorr) < self.lpc_order + 1:
                return None
            
            # Use Levinson-Durbin recursion
            lpc_coeffs, error = linalg.lstsq(
                linalg.toeplitz(autocorr[:self.lpc_order]),
                -autocorr[1:self.lpc_order + 1],
                rcond=None
            )[0:2]
            
            # Return [1, a1, a2, ..., ap]
            return np.concatenate([[1], lpc_coeffs])
        except (ValueError, np.linalg.LinAlgError, IndexError):
            return None
    
    def _compute_lpc_with_error(self, signal: np.ndarray) -> Tuple[Optional[np.ndarray], float]:
        """Compute LPC coefficients and prediction error variance"""
        try:
            # Compute autocorrelation
            autocorr = np.correlate(signal, signal, mode='full')
            autocorr = autocorr[len(autocorr)//2:]
            
            if len(autocorr) < self.lpc_order + 1:
                return None, float('inf')
            
            # Use Levinson-Durbin recursion
            lpc_coeffs, residuals, _, _ = linalg.lstsq(
                linalg.toeplitz(autocorr[:self.lpc_order]),
                -autocorr[1:self.lpc_order + 1],
                rcond=None
            )
            
            # Calculate prediction error variance
            error_var = autocorr[0] + np.dot(autocorr[1:self.lpc_order + 1], lpc_coeffs)
            
            # Return [1, a1, a2, ..., ap] and error variance
            return np.concatenate([[1], lpc_coeffs]), error_var
        except (ValueError, np.linalg.LinAlgError, IndexError):
            return None, float('inf')
    
    def _autocorrelation_matrix(self, signal: np.ndarray, order: int) -> np.ndarray:
        """Compute autocorrelation matrix"""
        autocorr = np.correlate(signal, signal, mode='full')
        autocorr = autocorr[len(autocorr)//2:]
        
        # Create Toeplitz matrix
        R = linalg.toeplitz(autocorr[:order + 1])
        return R
    
    def calculate_all_metrics(self, clean_signal: np.ndarray, 
                            noisy_signal: np.ndarray,
                            enhanced_signal: np.ndarray) -> dict:
        """
        Calculate all evaluation metrics
        
        Args:
            clean_signal: Original clean signal
            noisy_signal: Noisy signal
            enhanced_signal: Enhanced signal
        
        Returns:
            metrics: Dictionary containing all metrics
        """
        metrics = {}
        
        # Segmental SNR
        snr_enhanced, _ = self.segmental_snr(clean_signal, enhanced_signal)
        snr_noisy, _ = self.segmental_snr(clean_signal, noisy_signal)
        metrics['snr_seg'] = {
            'noisy': float(snr_noisy),
            'enhanced': float(snr_enhanced),
            'improvement': float(snr_enhanced - snr_noisy)
        }
        
        # Log-Likelihood Ratio
        try:
            llr = self.log_likelihood_ratio(clean_signal, enhanced_signal)
            metrics['llr'] = float(llr) if np.isfinite(llr) else None
        except (ValueError, np.linalg.LinAlgError):
            metrics['llr'] = None
        
        # Itakura-Saito Distance
        try:
            isd = self.itakura_saito_distance(clean_signal, enhanced_signal)
            metrics['isd'] = float(isd) if np.isfinite(isd) else None
        except (ValueError, np.linalg.LinAlgError):
            metrics['isd'] = None
        
        return metrics

