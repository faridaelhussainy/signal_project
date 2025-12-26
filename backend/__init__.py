"""
Speech Enhancement Backend Package

This package provides modules for speech enhancement using spectral subtraction algorithms.
"""

from .spectral_subtraction import SpectralSubtraction
from .audio_processing import AudioProcessor
from .noise_estimation import NoiseEstimator
from .evaluation_metrics import EvaluationMetrics

__all__ = [
    'SpectralSubtraction',
    'AudioProcessor',
    'NoiseEstimator',
    'EvaluationMetrics'
]

