import React from 'react';
import Paper from '@mui/material/Paper';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Button from '@mui/material/Button';
import DownloadIcon from '@mui/icons-material/Download';
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf';

const DownloadExport = ({ enhancedFile, metrics }) => {
  const handleDownload = () => {
    if (enhancedFile?.enhanced_file_id) {
      window.open(`/api/download/${enhancedFile.enhanced_file_id}`, '_blank');
    }
  };

  const handleExportReport = () => {
    // Create a simple text report
    const report = `
Speech Enhancement Report
========================

Algorithm: ${enhancedFile?.algorithm?.toUpperCase() || 'N/A'}

Evaluation Metrics:
-------------------
${metrics?.snr_seg ? `Segmental SNR: ${metrics.snr_seg.enhanced.toFixed(2)} dB (Improvement: ${metrics.snr_seg.improvement.toFixed(2)} dB)` : 'N/A'}
${metrics?.llr !== null && metrics?.llr !== undefined ? `Log-Likelihood Ratio: ${metrics.llr.toFixed(4)}` : 'LLR: N/A'}
${metrics?.isd !== null && metrics?.isd !== undefined ? `Itakura-Saito Distance: ${metrics.isd.toFixed(4)}` : 'ISD: N/A'}

Generated on: ${new Date().toLocaleString()}
    `;

    const blob = new Blob([report], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `enhancement_report_${enhancedFile?.enhanced_file_id}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <Paper elevation={3} sx={{ p: 4, mt: 3 }}>
      <Typography variant="h5" gutterBottom sx={{ fontWeight: 'bold' }}>
        Download & Export
      </Typography>

      <Box sx={{ display: 'flex', gap: 2, mt: 3, flexWrap: 'wrap' }}>
        <Button
          variant="contained"
          startIcon={<DownloadIcon />}
          onClick={handleDownload}
          size="large"
        >
          Download Enhanced Audio
        </Button>

        {metrics && (
          <Button
            variant="outlined"
            startIcon={<PictureAsPdfIcon />}
            onClick={handleExportReport}
            size="large"
          >
            Export Report
          </Button>
        )}
      </Box>
    </Paper>
  );
};

export default DownloadExport;

