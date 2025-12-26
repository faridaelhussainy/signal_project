"""
Flask API Server for Speech Enhancement System
"""

"""
Flask API Server for Speech Enhancement System
Provides REST API endpoints for audio enhancement using spectral subtraction.
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
from werkzeug.utils import secure_filename
from typing import Dict, Any, Tuple

from backend.spectral_subtraction import SpectralSubtraction
from backend.audio_processing import AudioProcessor
from backend.evaluation_metrics import EvaluationMetrics
from backend.utils import save_spectrogram, ensure_directory

# Constants
UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'results'
ALLOWED_EXTENSIONS = {'wav', 'WAV'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
DEFAULT_ALGORITHM = 'ss-h'
VALID_ALGORITHMS = ['ss', 'ss-h', 'ss-p']

# Initialize Flask app
app = Flask(__name__)
CORS(app)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create necessary directories
for folder in [UPLOAD_FOLDER, RESULTS_FOLDER]:
    ensure_directory(folder)


def allowed_file(filename: str) -> bool:
    """
    Check if file extension is allowed.
    
    Args:
        filename: Name of the file to check
        
    Returns:
        True if file extension is allowed, False otherwise
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def find_file_by_id(file_id: str, folder: str) -> str:
    """
    Find file by ID in specified folder.
    
    Args:
        file_id: UUID of the file
        folder: Folder to search in
        
    Returns:
        Full path to the file
        
    Raises:
        FileNotFoundError: If file is not found
    """
    files = [f for f in os.listdir(folder) if f.startswith(file_id)]
    if not files:
        raise FileNotFoundError(f"File with ID {file_id} not found in {folder}")
    return os.path.join(folder, files[0])


@app.route('/api/health', methods=['GET'])
def health_check() -> Tuple[Dict[str, str], int]:
    """
    Health check endpoint.
    
    Returns:
        JSON response indicating API status
    """
    return jsonify({
        'status': 'healthy',
        'message': 'Speech Enhancement API is running'
    }), 200


@app.route('/api/upload', methods=['POST'])
def upload_audio() -> Tuple[Dict[str, Any], int]:
    """
    Upload noisy audio file for enhancement.
    
    Request:
        - file: WAV audio file (multipart/form-data)
    
    Returns:
        JSON response with file information
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if not file.filename:
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Only WAV files are supported'}), 400
    
    try:
        file_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        file_ext = filename.rsplit('.', 1)[1]
        saved_filename = f"{file_id}.{file_ext}"
        file_path = os.path.join(UPLOAD_FOLDER, saved_filename)
        
        file.save(file_path)
        
        processor = AudioProcessor()
        audio_data, sample_rate = processor.load_audio(file_path)
        duration = len(audio_data) / sample_rate
        
        return jsonify({
            'file_id': file_id,
            'filename': filename,
            'duration': float(duration),
            'sample_rate': int(sample_rate),
            'channels': 1,
            'file_path': file_path
        }), 200
    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500


@app.route('/api/enhance', methods=['POST'])
def enhance_audio() -> Tuple[Dict[str, Any], int]:
    """
    Enhance audio using spectral subtraction algorithm.
    
    Request body:
        - file_id: UUID of uploaded audio file
        - algorithm: Algorithm variant ('ss', 'ss-h', 'ss-p')
    
    Returns:
        JSON response with enhanced file information
    """
    data = request.json or {}
    file_id = data.get('file_id')
    algorithm = data.get('algorithm', DEFAULT_ALGORITHM)
    
    if not file_id:
        return jsonify({'error': 'file_id is required'}), 400
    
    if algorithm not in VALID_ALGORITHMS:
        return jsonify({'error': f'Invalid algorithm. Use {", ".join(VALID_ALGORITHMS)}'}), 400
    
    try:
        file_path = find_file_by_id(file_id, UPLOAD_FOLDER)
        
        processor = AudioProcessor()
        noisy_audio, sample_rate = processor.load_audio(file_path)
        
        enhancer = SpectralSubtraction()
        enhanced_audio = enhancer.process(noisy_audio, algorithm)
        
        enhanced_file_id = str(uuid.uuid4())
        enhanced_filename = f"{enhanced_file_id}.wav"
        enhanced_file_path = os.path.join(RESULTS_FOLDER, enhanced_filename)
        processor.save_audio(enhanced_audio, enhanced_file_path, sample_rate)
        
        spectrogram_path = os.path.join(RESULTS_FOLDER, f"{enhanced_file_id}_spectrogram.png")
        try:
            save_spectrogram(enhanced_audio, sample_rate, spectrogram_path, 
                            f"Enhanced Audio - {algorithm.upper()}")
        except Exception as e:
            print(f"Warning: Could not generate spectrogram: {e}")
            spectrogram_path = None
        
        return jsonify({
            'enhanced_file_id': enhanced_file_id,
            'algorithm': algorithm,
            'file_path': enhanced_file_path,
            'spectrogram_path': spectrogram_path,
            'duration': float(len(enhanced_audio) / sample_rate)
        }), 200
    except FileNotFoundError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': f'Error enhancing audio: {str(e)}'}), 500


@app.route('/api/metrics', methods=['POST'])
def calculate_metrics() -> Tuple[Dict[str, Any], int]:
    """
    Calculate evaluation metrics for enhanced audio.
    
    Request body:
        - clean_file_id: UUID of clean reference audio
        - noisy_file_id: UUID of noisy audio
        - enhanced_file_id: UUID of enhanced audio
    
    Returns:
        JSON response with evaluation metrics
    """
    data = request.json or {}
    clean_file_id = data.get('clean_file_id')
    noisy_file_id = data.get('noisy_file_id')
    enhanced_file_id = data.get('enhanced_file_id')
    
    if not all([clean_file_id, noisy_file_id, enhanced_file_id]):
        return jsonify({'error': 'All file IDs are required'}), 400
    
    try:
        processor = AudioProcessor()
        
        clean_path = find_file_by_id(clean_file_id, UPLOAD_FOLDER)
        noisy_path = find_file_by_id(noisy_file_id, UPLOAD_FOLDER)
        enhanced_path = find_file_by_id(enhanced_file_id, RESULTS_FOLDER)
        
        clean_audio, sample_rate = processor.load_audio(clean_path)
        noisy_audio, _ = processor.load_audio(noisy_path)
        enhanced_audio, _ = processor.load_audio(enhanced_path)
        
        metrics_calc = EvaluationMetrics(sample_rate=sample_rate)
        metrics = metrics_calc.calculate_all_metrics(clean_audio, noisy_audio, enhanced_audio)
        
        return jsonify(metrics), 200
    except FileNotFoundError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': f'Error calculating metrics: {str(e)}'}), 500


@app.route('/api/download/<file_id>', methods=['GET'])
def download_audio(file_id: str):
    """
    Download processed audio file.
    
    Args:
        file_id: UUID of the file to download
    
    Returns:
        Audio file download
    """
    try:
        try:
            file_path = find_file_by_id(file_id, RESULTS_FOLDER)
            download_name = f"enhanced_{file_id}.wav"
        except FileNotFoundError:
            file_path = find_file_by_id(file_id, UPLOAD_FOLDER)
            download_name = f"audio_{file_id}.wav"
        
        return send_file(file_path, as_attachment=True, download_name=download_name)
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': f'Error downloading file: {str(e)}'}), 500


@app.route('/api/compare', methods=['POST'])
def compare_algorithms() -> Tuple[Dict[str, Any], int]:
    """
    Compare all three algorithms on the same audio file.
    
    Request body:
        - file_id: UUID of uploaded audio file
    
    Returns:
        JSON response with results for all three algorithms
    """
    data = request.json or {}
    file_id = data.get('file_id')
    
    if not file_id:
        return jsonify({'error': 'file_id is required'}), 400
    
    try:
        file_path = find_file_by_id(file_id, UPLOAD_FOLDER)
        processor = AudioProcessor()
        noisy_audio, sample_rate = processor.load_audio(file_path)
        
        enhancer = SpectralSubtraction()
        results = {}
        
        for algorithm in VALID_ALGORITHMS:
            enhanced_audio = enhancer.process(noisy_audio, algorithm)
            
            enhanced_file_id = str(uuid.uuid4())
            enhanced_filename = f"{enhanced_file_id}.wav"
            enhanced_file_path = os.path.join(RESULTS_FOLDER, enhanced_filename)
            processor.save_audio(enhanced_audio, enhanced_file_path, sample_rate)
            
            results[algorithm] = {
                'file_id': enhanced_file_id,
                'file_path': enhanced_file_path
            }
        
        return jsonify(results), 200
    except FileNotFoundError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': f'Error comparing algorithms: {str(e)}'}), 500


@app.route('/api/audio-info/<file_id>', methods=['GET'])
def get_audio_info(file_id: str) -> Tuple[Dict[str, Any], int]:
    """
    Get audio file information.
    
    Args:
        file_id: UUID of the audio file
    
    Returns:
        JSON response with audio file information
    """
    try:
        try:
            file_path = find_file_by_id(file_id, RESULTS_FOLDER)
        except FileNotFoundError:
            file_path = find_file_by_id(file_id, UPLOAD_FOLDER)
        
        processor = AudioProcessor()
        audio_data, sample_rate = processor.load_audio(file_path)
        
        return jsonify({
            'duration': float(len(audio_data) / sample_rate),
            'sample_rate': int(sample_rate),
            'samples': int(len(audio_data)),
            'file_path': file_path
        }), 200
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': f'Error getting audio info: {str(e)}'}), 500


@app.route('/api/spectrogram/<file_id>', methods=['GET'])
def get_spectrogram(file_id: str):
    """
    Get spectrogram image for enhanced audio.
    
    Args:
        file_id: UUID of the enhanced audio file
    
    Returns:
        PNG image file
    """
    try:
        spectrogram_files = [f for f in os.listdir(RESULTS_FOLDER) 
                            if f.startswith(file_id) and f.endswith('.png')]
        if not spectrogram_files:
            return jsonify({'error': 'Spectrogram not found'}), 404
        
        spectrogram_path = os.path.join(RESULTS_FOLDER, spectrogram_files[0])
        return send_file(spectrogram_path, mimetype='image/png')
    except Exception as e:
        return jsonify({'error': f'Error getting spectrogram: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

