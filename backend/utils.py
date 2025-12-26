"""
Utility functions for speech enhancement system
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import os


def save_spectrogram(audio_data: np.ndarray, sample_rate: int, 
                    output_path: str, title: str = "Spectrogram") -> None:
    """
    Save spectrogram as image
    
    Args:
        audio_data: Audio signal
        sample_rate: Sample rate
        output_path: Path to save image
        title: Plot title
    """
    plt.figure(figsize=(12, 6))
    plt.specgram(audio_data, Fs=sample_rate, NFFT=256, noverlap=128, 
                 window=np.hamming(256), cmap='viridis')
    plt.title(title)
    plt.xlabel('Time (s)')
    plt.ylabel('Frequency (Hz)')
    plt.colorbar(label='Magnitude (dB)')
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()


def ensure_directory(path: str) -> None:
    """
    Create directory if it doesn't exist.
    
    Args:
        path: Directory path to create
    """
    os.makedirs(path, exist_ok=True)

