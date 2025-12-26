# API Documentation

## Base URL
```
http://localhost:5000
```

## Endpoints

### 1. Health Check
**GET** `/api/health`

Check if the API server is running.

**Response:**
```json
{
  "status": "healthy",
  "message": "Speech Enhancement API is running"
}
```

---

### 2. Upload Audio
**POST** `/api/upload`

Upload an audio file for processing.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: Form data with `file` field containing WAV file

**Response:**
```json
{
  "file_id": "uuid-string",
  "filename": "original_filename.wav",
  "duration": 10.5,
  "sample_rate": 16000,
  "channels": 1,
  "file_path": "uploads/uuid.wav"
}
```

**Error Responses:**
- `400`: No file provided or invalid file type
- `500`: Error processing file

---

### 3. Add Noise
**POST** `/api/add-noise`

Add noise to a clean audio file.

**Request:**
```json
{
  "file_id": "uuid-string",
  "noise_type": "white|airport|babble|car|exhibition|restaurant|street|station|train|custom",
  "snr_db": 10,
  "noise_file_path": "path/to/custom/noise.wav"  // Required if noise_type is "custom"
}
```

**Response:**
```json
{
  "noisy_file_id": "uuid-string",
  "noise_type": "white",
  "snr_db": 10,
  "file_path": "uploads/uuid.wav"
}
```

**Error Responses:**
- `400`: Missing required fields
- `404`: File not found
- `500`: Error adding noise

---

### 4. Enhance Audio
**POST** `/api/enhance`

Process audio using spectral subtraction algorithm.

**Request:**
```json
{
  "file_id": "uuid-string",
  "algorithm": "ss|ss-h|ss-p"
}
```

**Algorithms:**
- `ss`: Basic Spectral Subtraction
- `ss-h`: Half-Wave Rectification (recommended)
- `ss-p`: Power Spectral Subtraction

**Response:**
```json
{
  "enhanced_file_id": "uuid-string",
  "algorithm": "ss-h",
  "file_path": "results/uuid.wav",
  "spectrogram_path": "results/uuid_spectrogram.png",
  "duration": 10.5
}
```

**Error Responses:**
- `400`: Missing file_id or invalid algorithm
- `404`: File not found
- `500`: Error processing audio

---

### 5. Calculate Metrics
**POST** `/api/metrics`

Calculate evaluation metrics for enhanced audio.

**Request:**
```json
{
  "clean_file_id": "uuid-string",
  "noisy_file_id": "uuid-string",
  "enhanced_file_id": "uuid-string"
}
```

**Response:**
```json
{
  "snr_seg": {
    "noisy": 5.2,
    "enhanced": 12.8,
    "improvement": 7.6
  },
  "llr": 0.45,
  "isd": 0.32
}
```

**Error Responses:**
- `400`: Missing required file IDs
- `404`: One or more files not found
- `500`: Error calculating metrics

---

### 6. Download Audio
**GET** `/api/download/<file_id>`

Download processed audio file.

**Response:**
- Content-Type: `audio/wav`
- File download

**Error Responses:**
- `404`: File not found
- `500`: Error downloading file

---

### 7. Compare Algorithms
**POST** `/api/compare`

Process audio with all three algorithms for comparison.

**Request:**
```json
{
  "file_id": "uuid-string"
}
```

**Response:**
```json
{
  "ss": {
    "file_id": "uuid-string",
    "file_path": "results/uuid.wav"
  },
  "ss-h": {
    "file_id": "uuid-string",
    "file_path": "results/uuid.wav"
  },
  "ss-p": {
    "file_id": "uuid-string",
    "file_path": "results/uuid.wav"
  }
}
```

**Error Responses:**
- `400`: Missing file_id
- `404`: File not found
- `500`: Error processing

---

### 8. Get Audio Info
**GET** `/api/audio-info/<file_id>`

Get information about an audio file.

**Response:**
```json
{
  "duration": 10.5,
  "sample_rate": 16000,
  "samples": 168000,
  "file_path": "uploads/uuid.wav"
}
```

**Error Responses:**
- `404`: File not found
- `500`: Error getting audio info

---

## Error Format

All error responses follow this format:
```json
{
  "error": "Error message description"
}
```

## File Formats

- **Supported Input:** WAV files (mono or stereo, any sample rate)
- **Output:** WAV files (mono, normalized)
- **Processing:** Audio is automatically converted to mono and resampled if needed

## Rate Limiting

Currently no rate limiting is implemented. For production use, consider adding rate limiting middleware.

## CORS

CORS is enabled for all origins. For production, restrict to specific domains.

