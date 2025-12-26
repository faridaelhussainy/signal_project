import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import Paper from '@mui/material/Paper';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Button from '@mui/material/Button';
import CircularProgress from '@mui/material/CircularProgress';
import Alert from '@mui/material/Alert';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import AudioFileIcon from '@mui/icons-material/AudioFile';
import axios from 'axios';
import AudioPlayer from './AudioPlayer';

const AudioUpload = ({ onFileUpload, processing }) => {
  const [uploadedFile, setUploadedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);

  const onDrop = useCallback(async (acceptedFiles) => {
    if (acceptedFiles.length === 0) return;

    const file = acceptedFiles[0];
    if (!file.name.toLowerCase().endsWith('.wav')) {
      setError('Please upload a WAV file');
      return;
    }

    setUploading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await axios.post('/api/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      const fileData = {
        ...response.data,
        originalFile: file,
      };

      setUploadedFile(fileData);
      onFileUpload(fileData);
    } catch (err) {
      setError(err.response?.data?.error || 'Error uploading file');
    } finally {
      setUploading(false);
    }
  }, [onFileUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'audio/wav': ['.wav'],
    },
    maxFiles: 1,
    disabled: uploading || processing,
  });

  return (
    <Paper elevation={3} sx={{ p: 4 }}>
      <Typography variant="h5" gutterBottom sx={{ mb: 3, fontWeight: 'bold' }}>
        Upload Noisy Audio File
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Upload a noisy audio file (WAV format) that you want to enhance
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {!uploadedFile ? (
        <Box
          {...getRootProps()}
          sx={{
            border: '2px dashed',
            borderColor: isDragActive ? 'primary.main' : 'grey.300',
            borderRadius: 2,
            p: 6,
            textAlign: 'center',
            cursor: uploading ? 'not-allowed' : 'pointer',
            backgroundColor: isDragActive ? 'action.hover' : 'background.paper',
            transition: 'all 0.3s',
            '&:hover': {
              borderColor: 'primary.main',
              backgroundColor: 'action.hover',
            },
          }}
        >
          <input {...getInputProps()} />
          {uploading ? (
            <Box>
              <CircularProgress sx={{ mb: 2 }} />
              <Typography>Uploading...</Typography>
            </Box>
          ) : (
            <Box>
              <CloudUploadIcon sx={{ fontSize: 60, color: 'primary.main', mb: 2 }} />
              <Typography variant="h6" gutterBottom>
                {isDragActive ? 'Drop the file here' : 'Drag & drop audio file here'}
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                or click to select a WAV file
              </Typography>
            </Box>
          )}
        </Box>
      ) : (
        <Box>
          <Paper elevation={1} sx={{ p: 3, mb: 2, backgroundColor: 'success.light', color: 'success.contrastText' }}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <AudioFileIcon sx={{ mr: 2 }} />
              <Box>
                <Typography variant="h6">{uploadedFile.filename}</Typography>
                <Typography variant="body2">
                  Duration: {uploadedFile.duration.toFixed(2)}s | 
                  Sample Rate: {uploadedFile.sample_rate} Hz
                </Typography>
              </Box>
            </Box>
            <AudioPlayer fileId={uploadedFile.file_id} />
          </Paper>
          <Button
            variant="outlined"
            onClick={() => {
              setUploadedFile(null);
              onFileUpload(null);
            }}
          >
            Upload Different File
          </Button>
        </Box>
      )}
    </Paper>
  );
};

export default AudioUpload;

