import React, { useState } from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Container from '@mui/material/Container';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Paper from '@mui/material/Paper';
import Tabs from '@mui/material/Tabs';
import Tab from '@mui/material/Tab';

import Header from './components/Header';
import AudioUpload from './components/AudioUpload';
import AlgorithmSelection from './components/AlgorithmSelection';
import ResultsDisplay from './components/ResultsDisplay';
import EvaluationMetrics from './components/EvaluationMetrics';
import DownloadExport from './components/DownloadExport';

const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
    background: {
      default: '#f5f5f5',
    },
  },
});

function App() {
  const [currentStep, setCurrentStep] = useState(0);
  const [uploadedFile, setUploadedFile] = useState(null);
  const [enhancedFile, setEnhancedFile] = useState(null);
  const [selectedAlgorithm, setSelectedAlgorithm] = useState('ss-h');
  const [metrics, setMetrics] = useState(null);
  const [processing, setProcessing] = useState(false);

  const handleFileUpload = (fileData) => {
    setUploadedFile(fileData);
    setEnhancedFile(null);
    setMetrics(null);
  };

  const handleEnhancement = (enhancedData) => {
    setEnhancedFile(enhancedData);
  };

  const handleMetricsCalculated = (metricsData) => {
    setMetrics(metricsData);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ minHeight: '100vh', backgroundColor: 'background.default' }}>
        <Header />
        <Container maxWidth="xl" sx={{ py: 4 }}>
          <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
            <Tabs
              value={currentStep}
              onChange={(e, newValue) => setCurrentStep(newValue)}
              variant="scrollable"
              scrollButtons="auto"
            >
              <Tab label="1. Upload Noisy Audio" />
              <Tab label="2. Select Algorithm" />
              <Tab label="3. Results" />
              <Tab label="4. Metrics" />
            </Tabs>
          </Paper>

          {currentStep === 0 && (
            <AudioUpload
              onFileUpload={handleFileUpload}
              processing={processing}
            />
          )}

          {currentStep === 1 && (
            <AlgorithmSelection
              uploadedFile={uploadedFile}
              selectedAlgorithm={selectedAlgorithm}
              onAlgorithmChange={setSelectedAlgorithm}
              onEnhancement={handleEnhancement}
              processing={processing}
              setProcessing={setProcessing}
            />
          )}

          {currentStep === 2 && (
            <ResultsDisplay
              uploadedFile={uploadedFile}
              enhancedFile={enhancedFile}
            />
          )}

          {currentStep === 3 && (
            <Box>
              <EvaluationMetrics
                uploadedFile={uploadedFile}
                enhancedFile={enhancedFile}
                onMetricsCalculated={handleMetricsCalculated}
                metrics={metrics}
                processing={processing}
                setProcessing={setProcessing}
              />
              {enhancedFile && (
                <DownloadExport
                  enhancedFile={enhancedFile}
                  metrics={metrics}
                />
              )}
            </Box>
          )}
        </Container>
      </Box>
    </ThemeProvider>
  );
}

export default App;

