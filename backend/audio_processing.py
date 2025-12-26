"""
Audio Processing Module
Handles audio file I/O, framing, windowing, and reconstruction
"""

import numpy as np
import librosa
import soundfile as sf
from typing import Tuple, Optional


class AudioProcessor:
    """Handles audio file operations and signal processing"""
    
    def __init__(self, frame_size: int = 160, overlap: float = 0.5, window_type: str = 'hamming'):
        """
        Initialize audio processor
        
        Args:
            frame_size: Number of samples per frame (default: 160)
            overlap: Overlap percentage (default: 0.5 for 50%)
            window_type: Type of window ('hamming', 'hanning', 'blackman')
        """
        self.frame_size = frame_size
        self.overlap = overlap
        self.hop_size = int(frame_size * (1 - overlap))
        self.window_type = window_type
        self.window = self._create_window(window_type, frame_size)
    
    def _create_window(self, window_type: str, size: int) -> np.ndarray:
        """Create window function"""
        if window_type == 'hamming':
            return np.hamming(size)
        elif window_type == 'hanning':
            return np.hanning(size)
        elif window_type == 'blackman':
            return np.blackman(size)
        else:
            return np.ones(size)
    
    def load_audio(self, file_path: str, target_sr: Optional[int] = None) -> Tuple[np.ndarray, int]:
        """
        Load audio file
        
        Args:
            file_path: Path to audio file
            target_sr: Target sample rate (resamples if different)
        
        Returns:
            audio_data: Audio signal as numpy array
            sample_rate: Sample rate
        """
        try:
            audio_data, sample_rate = librosa.load(file_path, sr=target_sr, mono=True)
            return audio_data, sample_rate
        except Exception as e:
            raise ValueError(f"Error loading audio file: {str(e)}")
    
    def save_audio(self, audio_data: np.ndarray, file_path: str, sample_rate: int):
        """
        Save audio to file
        
        Args:
            audio_data: Audio signal as numpy array
            file_path: Output file path
            sample_rate: Sample rate
        """
        try:
            # Normalize to prevent clipping
            max_val = np.max(np.abs(audio_data))
            if max_val > 1.0:
                audio_data = audio_data / max_val
            
            sf.write(file_path, audio_data, sample_rate)
        except Exception as e:
            raise ValueError(f"Error saving audio file: {str(e)}")
    
    def frame_signal(self, signal: np.ndarray) -> np.ndarray:
        """
        Segment signal into frames with overlap
        
        Args:
            signal: Input audio signal
        
        Returns:
            frames: 2D array where each row is a frame
        """
        # Pad signal to ensure complete frames
        num_frames = int(np.ceil((len(signal) - self.frame_size) / self.hop_size)) + 1
        padded_length = (num_frames - 1) * self.hop_size + self.frame_size
        padded_signal = np.pad(signal, (0, padded_length - len(signal)), mode='constant')
        
        frames = []
        for i in range(num_frames):
            start = i * self.hop_size
            end = start + self.frame_size
            frame = padded_signal[start:end]
            frames.append(frame)
        
        return np.array(frames)
    
    def apply_window(self, frames: np.ndarray) -> np.ndarray:
        """
        Apply window function to frames
        
        Args:
            frames: 2D array of frames
        
        Returns:
            windowed_frames: Windowed frames
        """
        return frames * self.window
    
    def overlap_add(self, frames: np.ndarray, original_length: int) -> np.ndarray:
        """
        Reconstruct signal from frames using overlap-add method
        
        Args:
            frames: 2D array of frames
            original_length: Original signal length
        
        Returns:
            reconstructed_signal: Reconstructed audio signal
        """
        reconstructed = np.zeros((len(frames) - 1) * self.hop_size + self.frame_size)
        
        for i, frame in enumerate(frames):
            start = i * self.hop_size
            end = start + len(frame)
            reconstructed[start:end] += frame
        
        # Trim to original length
        return reconstructed[:original_length]
    
    def compute_fft(self, frames: np.ndarray, n_fft: Optional[int] = None) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute FFT for each frame
        
        Args:
            frames: 2D array of frames
            n_fft: FFT size (default: frame_size)
        
        Returns:
            magnitude_spectrum: Magnitude spectrum
            phase_spectrum: Phase spectrum
        """
        if n_fft is None:
            n_fft = self.frame_size
        
        fft_frames = np.fft.rfft(frames, n=n_fft, axis=1)
        magnitude_spectrum = np.abs(fft_frames)
        phase_spectrum = np.angle(fft_frames)
        
        return magnitude_spectrum, phase_spectrum
    
    def compute_ifft(self, magnitude_spectrum: np.ndarray, phase_spectrum: np.ndarray, 
                     n_fft: Optional[int] = None) -> np.ndarray:
        """
        Compute IFFT to reconstruct time-domain frames
        
        Args:
            magnitude_spectrum: Magnitude spectrum
            phase_spectrum: Phase spectrum
            n_fft: FFT size (default: frame_size)
        
        Returns:
            time_frames: Time-domain frames
        """
        if n_fft is None:
            n_fft = self.frame_size
        
        complex_spectrum = magnitude_spectrum * np.exp(1j * phase_spectrum)
        time_frames = np.fft.irfft(complex_spectrum, n=n_fft, axis=1)
        
        return time_frames

