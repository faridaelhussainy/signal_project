import React from 'react';
import AppBar from '@mui/material/AppBar';
import Toolbar from '@mui/material/Toolbar';
import Typography from '@mui/material/Typography';
import Box from '@mui/material/Box';

const Header = () => {
  return (
    <AppBar position="static" elevation={2}>
      <Toolbar>
        <Box sx={{ flexGrow: 1 }}>
          <Typography variant="h5" component="div" sx={{ fontWeight: 'bold' }}>
            Speech Enhancement using Spectral Subtraction
          </Typography>
          <Typography variant="caption" sx={{ opacity: 0.9 }}>
            Based on IJERT 2021 Research Paper
          </Typography>
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default Header;

