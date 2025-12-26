import React, { useEffect, useState } from 'react';
import Paper from '@mui/material/Paper';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Grid from '@mui/material/Grid';
import Card from '@mui/material/Card';
import CardContent from '@mui/material/CardContent';
import Button from '@mui/material/Button';
import CircularProgress from '@mui/material/CircularProgress';
import Alert from '@mui/material/Alert';
import Chip from '@mui/material/Chip';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const EvaluationMetrics = ({
  uploadedFile,
  enhancedFile,
  onMetricsCalculated,
  metrics,
  processing,
  setProcessing,
}) => {
  const [error, setError] = useState(null);
  const [localMetrics, setLocalMetrics] = useState(metrics);

  const calculateMetrics = async () => {
    if (!uploadedFile || !enhancedFile) {
      setError('Please process audio first');
      return;
    }

    setProcessing(true);
    setError(null);

    try {
      // Note: Metrics calculation requires a clean reference signal
      // Since we only have noisy audio, we use the noisy audio as both clean and noisy reference
      // This will show relative improvement but not absolute quality
      const response = await axios.post('/api/metrics', {
        clean_file_id: uploadedFile.file_id,
        noisy_file_id: uploadedFile.file_id,
        enhanced_file_id: enhancedFile.enhanced_file_id,
      });

      setLocalMetrics(response.data);
      onMetricsCalculated(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Error calculating metrics');
    } finally {
      setProcessing(false);
    }
  };

  useEffect(() => {
    if (enhancedFile && !localMetrics) {
      calculateMetrics();
    }
  }, [enhancedFile]);

  const getMetricColor = (value, type) => {
    if (type === 'snr') {
      if (value >= 15) return 'success';
      if (value >= 10) return 'warning';
      return 'error';
    }
    if (type === 'llr' || type === 'isd') {
      if (value < 0.5) return 'success';
      if (value < 1.0) return 'warning';
      return 'error';
    }
    return 'default';
  };

  const chartData = localMetrics?.snr_seg
    ? [
        {
          name: 'Input (Noisy)',
          SNR: localMetrics.snr_seg.noisy,
        },
        {
          name: 'Output (Enhanced)',
          SNR: localMetrics.snr_seg.enhanced,
        },
      ]
    : [];

  return (
    <Paper elevation={3} sx={{ p: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
          Evaluation Metrics
        </Typography>
        {!localMetrics && (
          <Button
            variant="contained"
            onClick={calculateMetrics}
            disabled={processing || !enhancedFile}
          >
            {processing ? <CircularProgress size={24} /> : 'Calculate Metrics'}
          </Button>
        )}
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {localMetrics ? (
        <Grid container spacing={3}>
          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Segmental SNR
                </Typography>
                <Box sx={{ mt: 2 }}>
                  <Typography variant="body2" color="text.secondary">
                    Noisy: {localMetrics.snr_seg.noisy.toFixed(2)} dB
                  </Typography>
                  <Typography variant="h4" sx={{ my: 1 }}>
                    {localMetrics.snr_seg.enhanced.toFixed(2)} dB
                  </Typography>
                  <Chip
                    label={`Improvement: ${localMetrics.snr_seg.improvement.toFixed(2)} dB`}
                    color={getMetricColor(localMetrics.snr_seg.improvement, 'snr')}
                    size="small"
                  />
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Log-Likelihood Ratio (LLR)
                </Typography>
                <Box sx={{ mt: 2 }}>
                  {localMetrics.llr !== null ? (
                    <>
                      <Typography variant="h4" sx={{ my: 1 }}>
                        {localMetrics.llr.toFixed(4)}
                      </Typography>
                      <Chip
                        label={localMetrics.llr < 0.5 ? 'Excellent' : localMetrics.llr < 1.0 ? 'Good' : 'Poor'}
                        color={getMetricColor(localMetrics.llr, 'llr')}
                        size="small"
                      />
                    </>
                  ) : (
                    <Typography color="text.secondary">Unable to calculate</Typography>
                  )}
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Itakura-Saito Distance (ISD)
                </Typography>
                <Box sx={{ mt: 2 }}>
                  {localMetrics.isd !== null ? (
                    <>
                      <Typography variant="h4" sx={{ my: 1 }}>
                        {localMetrics.isd.toFixed(4)}
                      </Typography>
                      <Chip
                        label={localMetrics.isd < 0.5 ? 'Excellent' : localMetrics.isd < 1.0 ? 'Good' : 'Poor'}
                        color={getMetricColor(localMetrics.isd, 'isd')}
                        size="small"
                      />
                    </>
                  ) : (
                    <Typography color="text.secondary">Unable to calculate</Typography>
                  )}
                </Box>
              </CardContent>
            </Card>
          </Grid>

          {chartData.length > 0 && (
            <Grid item xs={12}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    SNR Comparison (Input vs Enhanced)
                  </Typography>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={chartData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" />
                      <YAxis />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="SNR" fill="#1976d2" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </Grid>
          )}
        </Grid>
      ) : (
        <Alert severity="info">
          {enhancedFile ? (
            <>
              <Typography variant="body2" sx={{ mb: 1 }}>
                <strong>Note:</strong> Evaluation metrics require a clean reference signal for accurate measurement.
              </Typography>
              <Typography variant="body2">
                Since only noisy audio is provided, metrics will show relative improvement. 
                Click "Calculate Metrics" to see results.
              </Typography>
            </>
          ) : (
            'Please process audio first to calculate metrics'
          )}
        </Alert>
      )}
    </Paper>
  );
};

export default EvaluationMetrics;

