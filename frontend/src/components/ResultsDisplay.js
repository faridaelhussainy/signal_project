import React, { useEffect, useRef, useState } from 'react';
import Paper from '@mui/material/Paper';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Grid from '@mui/material/Grid';
import Card from '@mui/material/Card';
import CardContent from '@mui/material/CardContent';
import AudioPlayer from './AudioPlayer';
import axios from 'axios';

const ResultsDisplay = ({ uploadedFile, enhancedFile }) => {
  const [spectrograms, setSpectrograms] = useState({});

  useEffect(() => {
    // Load spectrograms if available
    if (enhancedFile?.enhanced_file_id) {
      setSpectrograms(prev => ({
        ...prev,
        enhanced: `/api/spectrogram/${enhancedFile.enhanced_file_id}`,
      }));
    }
  }, [enhancedFile]);

  if (!uploadedFile) {
    return (
      <Paper elevation={3} sx={{ p: 4 }}>
        <Typography>Please upload and process an audio file first.</Typography>
      </Paper>
    );
  }

  return (
    <Paper elevation={3} sx={{ p: 4 }}>
      <Typography variant="h5" gutterBottom sx={{ mb: 3, fontWeight: 'bold' }}>
        Results Comparison
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} md={enhancedFile ? 6 : 12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Noisy Audio (Input)
              </Typography>
              <AudioPlayer fileId={uploadedFile.file_id} />
            </CardContent>
          </Card>
        </Grid>

        {enhancedFile && (
          <Grid item xs={12} md={6}>
            <Card sx={{ border: 2, borderColor: 'success.main' }}>
              <CardContent>
                <Typography variant="h6" gutterBottom color="success.main">
                  Enhanced Audio (Output)
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                  Algorithm: {enhancedFile.algorithm.toUpperCase()}
                </Typography>
                <AudioPlayer fileId={enhancedFile.enhanced_file_id} />
              </CardContent>
            </Card>
          </Grid>
        )}
      </Grid>

      {enhancedFile && spectrograms.enhanced && (
        <Box sx={{ mt: 4 }}>
          <Typography variant="h6" gutterBottom>
            Spectrogram
          </Typography>
          <Paper elevation={1} sx={{ p: 2 }}>
            <img
              src={spectrograms.enhanced}
              alt="Enhanced Audio Spectrogram"
              style={{ width: '100%', height: 'auto' }}
            />
          </Paper>
        </Box>
      )}
    </Paper>
  );
};

export default ResultsDisplay;

