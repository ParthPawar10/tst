import React from 'react';
import { Box, Typography, Button, Alert, Divider } from '@mui/material';

interface ValidationWorkspaceProps {
  task: any;
  onComplete: () => void;
  onCancel: () => void;
}

const ValidationWorkspace: React.FC<ValidationWorkspaceProps> = ({ task, onComplete, onCancel }) => {
  return (
    <Box sx={{ p: 3, height: '100%' }}>
      <Alert severity="info" sx={{ mb: 3 }}>
        <Typography variant="body2">
          <strong>Validation Workspace:</strong> This is where validators review and validate annotator submissions. 
          Compare original data with annotations and provide quality feedback.
        </Typography>
      </Alert>
      
      <Typography variant="h6" gutterBottom>
        Validating: {task.title}
      </Typography>
      
      <Typography variant="body2" color="text.secondary" paragraph>
        Annotated by: {task.annotator_name}
      </Typography>
      
      <Typography variant="body2" color="text.secondary" paragraph>
        Submitted: {new Date(task.submitted_at).toLocaleString()}
      </Typography>
      
      <Divider sx={{ my: 2 }} />
      
      <Box sx={{ display: 'flex', gap: 3, mb: 3 }}>
        <Box sx={{ 
          flex: 1,
          border: '1px solid #e0e0e0', 
          borderRadius: 1,
          p: 2
        }}>
          <Typography variant="subtitle1" gutterBottom>
            📄 Original Data
          </Typography>
          <Box sx={{ 
            height: '200px', 
            border: '2px dashed #ccc', 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'center',
            borderRadius: 1
          }}>
            <Typography variant="body2" color="text.secondary">
              Original content to be annotated
            </Typography>
          </Box>
        </Box>
        
        <Box sx={{ 
          flex: 1,
          border: '1px solid #e0e0e0', 
          borderRadius: 1,
          p: 2
        }}>
          <Typography variant="subtitle1" gutterBottom>
            ✅ Annotator's Work
          </Typography>
          <Box sx={{ 
            height: '200px', 
            border: '2px dashed #4caf50', 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'center',
            borderRadius: 1
          }}>
            <Typography variant="body2" color="text.secondary">
              Annotator's submission
            </Typography>
          </Box>
        </Box>
      </Box>
      
      <Box sx={{ 
        border: '1px solid #e0e0e0', 
        borderRadius: 1,
        p: 2,
        mb: 3
      }}>
        <Typography variant="subtitle1" gutterBottom>
          🔍 Validation Tools
        </Typography>
        <Box sx={{ 
          height: '150px', 
          border: '2px dashed #ff9800', 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center',
          borderRadius: 1
        }}>
          <Typography variant="body2" color="text.secondary" textAlign="center">
            Quality assessment controls
            <br />
            • Approve/Reject options
            <br />
            • Feedback forms
            <br />
            • Quality scoring
          </Typography>
        </Box>
      </Box>
      
      <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2 }}>
        <Button variant="outlined" onClick={onCancel}>
          Cancel
        </Button>
        <Button variant="outlined" color="error">
          Reject & Send Back
        </Button>
        <Button variant="contained" color="success" onClick={onComplete}>
          Approve & Complete
        </Button>
      </Box>
    </Box>
  );
};

export default ValidationWorkspace;
