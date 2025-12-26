import React, { useState } from 'react';
import Paper from '@mui/material/Paper';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Radio from '@mui/material/Radio';
import RadioGroup from '@mui/material/RadioGroup';
import FormControlLabel from '@mui/material/FormControlLabel';
import FormControl from '@mui/material/FormControl';
import FormLabel from '@mui/material/FormLabel';
import Button from '@mui/material/Button';
import Alert from '@mui/material/Alert';
import CircularProgress from '@mui/material/CircularProgress';
import Card from '@mui/material/Card';
import CardContent from '@mui/material/CardContent';
import axios from 'axios';

const ALGORITHMS = [
  {
    value: 'ss',
    name: 'Basic Spectral Subtraction (SS)',
    description: 'Direct magnitude subtraction without handling negative values. Formula: Y[k] = |X[k]| - |D[k]|',
  },
  {
    value: 'ss-h',
    name: 'Half-Wave Rectification (SS-H)',
    description: 'Replaces negative values with zeros. Formula: Y[k] = max(|X[k]| - |D[k]|, 0)',
  },
  {
    value: 'ss-p',
    name: 'Power Spectral Subtraction (SS-P)',
    description: 'Operates on power spectrum. Formula: Y[k] = max(|X[k]|² - |D[k]|², 0)',
  },
];

const AlgorithmSelection = ({
  uploadedFile,
  selectedAlgorithm,
  onAlgorithmChange,
  onEnhancement,
  processing,
  setProcessing,
}) => {
  const [error, setError] = useState(null);
  const [enhancedFile, setEnhancedFile] = useState(null);

  const handleProcess = async () => {
    if (!uploadedFile) return;

    setProcessing(true);
    setError(null);

    try {
      const response = await axios.post('/api/enhance', {
        file_id: uploadedFile.file_id,
        algorithm: selectedAlgorithm,
      });

      const enhancedData = {
        ...response.data,
        algorithm: selectedAlgorithm,
      };

      setEnhancedFile(enhancedData);
      onEnhancement(enhancedData);
    } catch (err) {
      setError(err.response?.data?.error || 'Error processing audio');
    } finally {
      setProcessing(false);
    }
  };

  if (!uploadedFile) {
    return (
      <Paper elevation={3} sx={{ p: 4 }}>
        <Alert severity="info">Please upload an audio file first.</Alert>
      </Paper>
    );
  }

  return (
    <Paper elevation={3} sx={{ p: 4 }}>
      <Typography variant="h5" gutterBottom sx={{ mb: 3, fontWeight: 'bold' }}>
        Select Enhancement Algorithm
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      <FormControl component="fieldset" sx={{ mb: 4, width: '100%' }}>
        <FormLabel component="legend" sx={{ mb: 2, fontWeight: 'bold' }}>
          Algorithm Variants
        </FormLabel>
        <RadioGroup
          value={selectedAlgorithm}
          onChange={(e) => onAlgorithmChange(e.target.value)}
        >
          {ALGORITHMS.map((algo) => (
            <Card
              key={algo.value}
              sx={{
                mb: 2,
                border: selectedAlgorithm === algo.value ? 2 : 1,
                borderColor: selectedAlgorithm === algo.value ? 'primary.main' : 'grey.300',
              }}
            >
              <CardContent>
                <FormControlLabel
                  value={algo.value}
                  control={<Radio />}
                  label={
                    <Box>
                      <Typography variant="h6">{algo.name}</Typography>
                      <Typography variant="body2" color="text.secondary">
                        {algo.description}
                      </Typography>
                    </Box>
                  }
                />
              </CardContent>
            </Card>
          ))}
        </RadioGroup>
      </FormControl>

      <Button
        variant="contained"
        size="large"
        onClick={handleProcess}
        disabled={processing}
        fullWidth
        sx={{ py: 2, fontSize: '1.1rem' }}
      >
        {processing ? (
          <CircularProgress size={24} color="inherit" />
        ) : (
          'Process Audio'
        )}
      </Button>

      {enhancedFile && (
        <Alert severity="success" sx={{ mt: 2 }}>
          Audio processed successfully using {ALGORITHMS.find(a => a.value === selectedAlgorithm)?.name}!
        </Alert>
      )}
    </Paper>
  );
};

export default AlgorithmSelection;

