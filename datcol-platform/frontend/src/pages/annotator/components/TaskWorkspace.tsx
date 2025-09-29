import React from 'react';
import { Box, Typography, Button, Alert } from '@mui/material';

interface TaskWorkspaceProps {
  task: any;
  onComplete: () => void;
  onCancel: () => void;
}

const TaskWorkspace: React.FC<TaskWorkspaceProps> = ({ task, onComplete, onCancel }) => {
  return (
    <Box sx={{ p: 3, height: '100%' }}>
      <Alert severity="info" sx={{ mb: 3 }}>
        <Typography variant="body2">
          <strong>Task Workspace:</strong> This is where annotators will work on their assigned tasks. 
          The interface will be customized based on the task type (text, audio, image, video).
        </Typography>
      </Alert>
      
      <Typography variant="h6" gutterBottom>
        Task: {task.title}
      </Typography>
      
      <Typography variant="body1" paragraph>
        Description: {task.description}
      </Typography>
      
      <Typography variant="body2" color="text.secondary" paragraph>
        Task Type: {task.task_type}
      </Typography>
      
      <Typography variant="body2" color="text.secondary" paragraph>
        Data Type: {task.data_type}
      </Typography>
      
      <Box sx={{ 
        height: '300px', 
        border: '2px dashed #ccc', 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center',
        mb: 3,
        borderRadius: 1
      }}>
        <Typography variant="body2" color="text.secondary">
          📝 Annotation Interface Will Be Here
          <br />
          • Text annotations, image labeling, audio transcription
          <br />
          • Task-specific tools and controls
          <br />
          • Quality validation features
        </Typography>
      </Box>
      
      <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2 }}>
        <Button variant="outlined" onClick={onCancel}>
          Cancel
        </Button>
        <Button variant="contained" onClick={onComplete}>
          Complete Task
        </Button>
      </Box>
    </Box>
  );
};

export default TaskWorkspace;
