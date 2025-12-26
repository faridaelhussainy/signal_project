# Speech Enhancement using Spectral Subtraction

A complete speech enhancement system implementing three variants of spectral subtraction algorithms based on the IJERT 2021 research paper "Speech Enhancement using Spectral Subtraction".

## Features

### Backend (Python)
- **Three Algorithm Variants:**
  - Basic Spectral Subtraction (SS)
  - Half-Wave Rectification (SS-H)
  - Power Spectral Subtraction (SS-P)

- **Signal Processing Pipeline:**
  - Frame segmentation (160 samples per frame)
  - Hamming windowing with 50% overlap
  - FFT/IFFT transformation
  - Noise estimation from initial frames
  - Overlap-add reconstruction

- **Evaluation Metrics:**
  - Segmental SNR (Signal-to-Noise Ratio)
  - Log-Likelihood Ratio (LLR)
  - Itakura-Saito Distance (ISD)

- **Noise Addition:**
  - Support for 8 noise types (Airport, Babble, Car, Exhibition, Restaurant, Street, Station, Train)
  - Adjustable SNR levels (0-20 dB)
  - Custom noise file support

### Frontend (React)
- Modern, intuitive web interface
- Drag-and-drop audio upload
- Real-time audio playback
- Visual comparison of original, noisy, and enhanced audio
- Spectrogram visualization
- Interactive evaluation metrics display
- Download and export functionality

## Installation

### Prerequisites
- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn

### Backend Setup

1. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

## Usage

### Starting the Backend Server

From the project root directory:
```bash
python app.py
```

The API server will start on `http://localhost:5000`

### Starting the Frontend

From the frontend directory:
```bash
npm start
```

The frontend will be available at `http://localhost:3000`

## Project Structure

```
signal_project/
├── backend/
│   ├── __init__.py
│   ├── spectral_subtraction.py    # Main algorithm implementation
│   ├── audio_processing.py         # Audio I/O, framing, windowing
│   ├── noise_estimation.py         # Noise estimation and addition
│   ├── evaluation_metrics.py       # SNR, LLR, ISD metrics
│   └── utils.py                    # Utility functions
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/            # React components
│   │   ├── App.js
│   │   └── index.js
│   └── package.json
├── app.py                          # Flask API server
├── uploads/                        # Uploaded audio files
├── results/                        # Enhanced audio outputs
├── noise_samples/                  # Noise sample files
├── test_audio/                     # Test audio files
├── requirements.txt
└── README.md
```

## API Endpoints

- `GET /api/health` - Health check
- `POST /api/upload` - Upload audio file
- `POST /api/add-noise` - Add noise to audio
- `POST /api/enhance` - Process audio with selected algorithm
- `POST /api/metrics` - Calculate evaluation metrics
- `GET /api/download/<file_id>` - Download processed audio
- `POST /api/compare` - Compare all three algorithms
- `GET /api/audio-info/<file_id>` - Get audio file information

## Algorithm Details

### Basic Spectral Subtraction (SS)
Direct magnitude subtraction:
```
Y[k] = |X[k]| - |D[k]|
```

### Half-Wave Rectification (SS-H)
Replaces negative values with zeros:
```
Y[k] = max(|X[k]| - |D[k]|, 0)
```

### Power Spectral Subtraction (SS-P)
Operates on power spectrum:
```
Y[k] = max(|X[k]|² - |D[k]|², 0)
```

## Processing Parameters

- **Frame Size:** 160 samples
- **Overlap:** 50% (80 samples hop size)
- **Window:** Hamming window
- **Noise Estimation:** First 5 frames (assuming initial silence)
- **FFT Size:** 160 points (default)

## Evaluation Metrics

### Segmental SNR
Measures signal quality improvement in dB. Higher values indicate better enhancement.

### Log-Likelihood Ratio (LLR)
Spectral distance measure using LPC coefficients. Lower values indicate better quality.

### Itakura-Saito Distance (ISD)
Spectral distance measure. Lower values indicate better quality.

## Adding Noise Samples

Place noise WAV files in the `noise_samples/` directory with names:
- `airport.wav`
- `babble.wav`
- `car.wav`
- `exhibition.wav`
- `restaurant.wav`
- `street.wav`
- `station.wav`
- `train.wav`

## Testing

1. Upload a clean speech audio file (WAV format)
2. Optionally add noise for testing
3. Select an enhancement algorithm
4. Process the audio
5. View results and evaluation metrics
6. Download enhanced audio

## Performance

- Processes 10-second audio clips in under 5 seconds
- Supports audio files up to 5 minutes duration
- Real-time audio playback in browser

## Troubleshooting

### Backend Issues
- Ensure all Python dependencies are installed
- Check that port 5000 is not in use
- Verify audio file format (WAV, mono or stereo)

### Frontend Issues
- Clear browser cache
- Check that backend is running on port 5000
- Verify Node.js version compatibility

## License

This project is for educational and research purposes, based on the IJERT 2021 paper "Speech Enhancement using Spectral Subtraction".

## References

- Research Paper: "Speech Enhancement using Spectral Subtraction" (IJERT 2021)
- Libraries: NumPy, SciPy, Librosa, SoundFile, Matplotlib, React, Material-UI

## Contributing

This is a research implementation project. For improvements or bug fixes, please ensure code follows the existing structure and includes appropriate documentation.

