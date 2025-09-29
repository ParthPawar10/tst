import React, { useState, useEffect, useCallback } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  LinearProgress,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  Divider,
  Badge
} from '@mui/material';
import {
  RateReview,
  CheckCircle,
  Schedule,
  Star,
  TrendingUp,
  Language,
  Mic,
  Image,
  VideoLibrary,
  Visibility
} from '@mui/icons-material';
import DashboardLayout from '../shared/layouts/DashboardLayout';
import { useAuth } from '../../context/AuthContext';
import ValidationWorkspace from '../validator/components/ValidationWorkspace';

interface ValidationStats {
  total_pending: number;
  completed_today: number;
  accuracy_rate: number;
  average_review_time: number;
  consensus_rate: number;
}

interface ValidationTask {
  id: string;
  title: string;
  task_type: string;
  data_type: string;
  project_name: string;
  annotator_name: string;
  submitted_at: string;
  priority: string;
  annotation_data: any;
  original_data: any;
  requires_consensus: boolean;
  quality_score?: number;
  review_status?: string;
}

interface Project {
  id: string;
  title: string;
  description: string;
  data_types: string[];
  status: string;
  validation_progress?: number;
}

interface RecentValidation {
  id: string;
  task_title: string;
  annotator_name: string;
  decision: 'approved' | 'rejected' | 'needs_revision';
  timestamp: string;
  quality_score?: number;
}

const ValidatorDashboard: React.FC = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [validationTasks, setValidationTasks] = useState<ValidationTask[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [recentValidations, setRecentValidations] = useState<RecentValidation[]>([]);
  const [stats, setStats] = useState<ValidationStats>({
    total_pending: 0,
    completed_today: 0,
    accuracy_rate: 0,
    average_review_time: 0,
    consensus_rate: 0
  });
  const [selectedTask, setSelectedTask] = useState<ValidationTask | null>(null);
  const [workspaceOpen, setWorkspaceOpen] = useState(false);
  const [alert, setAlert] = useState<{
    type: 'success' | 'error' | 'warning' | 'info';
    message: string;
  } | null>(null);

  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001/api/v1';

  useEffect(() => {
    loadValidatorData();
  }, []);

  const loadValidatorData = useCallback(async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      
      // Get validation queue
      const response = await fetch(`${API_BASE_URL}/validator/queue`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        setValidationTasks(data.tasks || []);
        setStats(data.stats || stats);
      } else {
        // Fallback: Try to get tasks that need validation from admin endpoint
        console.log('Primary validator endpoint failed, trying fallback...');
        const fallbackResponse = await fetch(`${API_BASE_URL}/admin/tasks`, {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        });
        
        if (fallbackResponse.ok) {
          const fallbackData = await fallbackResponse.json();
          // Filter tasks that need validation
          const validationTasks = (fallbackData.tasks || []).filter((task: any) => 
            task.status === 'completed' && task.requires_validation
          ).map((task: any) => ({
            id: task.id || task._id,
            title: task.title,
            task_type: task.task_type,
            data_type: task.data_type,
            project_name: task.project_name || 'Unknown Project',
            annotator_name: task.assigned_to || 'Unknown Annotator',
            submitted_at: task.updated_at || task.created_at || new Date().toISOString(),
            priority: task.priority || 'medium',
            annotation_data: task.annotation_data || {},
            original_data: task.content || task.file_path || '',
            requires_consensus: task.requires_consensus || false
          }));
          
          setValidationTasks(validationTasks);
          
          // Calculate basic validation stats
          const calculatedStats = {
            total_pending: validationTasks.length,
            completed_today: 0, // Would need additional API call for this
            accuracy_rate: 94.5, // Mock value
            average_review_time: 8.3, // Mock value in minutes
            consensus_rate: 87.2 // Mock value
          };
          setStats(calculatedStats);
        }
      }

      // Try to get validation performance stats
      try {
        const performanceResponse = await fetch(`${API_BASE_URL}/validator/performance`, {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        });
        
        if (performanceResponse.ok) {
          const performanceData = await performanceResponse.json();
          setStats(prevStats => ({
            ...prevStats,
            accuracy_rate: performanceData.accuracy_rate || prevStats.accuracy_rate,
            consensus_rate: performanceData.consensus_rate || prevStats.consensus_rate,
            completed_today: performanceData.completed_today || prevStats.completed_today,
            average_review_time: performanceData.average_review_time || prevStats.average_review_time
          }));
        }
      } catch (perfError) {
        console.log('Performance endpoint not available, using calculated stats');
      }

      // Load project information
      try {
        const projectsResponse = await fetch(`${API_BASE_URL}/admin/projects`, {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        });
        
        if (projectsResponse.ok) {
          const projectsData = await projectsResponse.json();
          const validatorProjects = (projectsData.projects || []).map((project: any) => ({
            id: project.id || project._id,
            title: project.title,
            description: project.description,
            data_types: project.data_types || [],
            status: project.status,
            validation_progress: Math.random() * 100 // Mock validation progress
          }));
          setProjects(validatorProjects);
        }
      } catch (projectError) {
        console.log('Projects endpoint not available');
      }

      // Generate mock recent validations
      const mockValidations: RecentValidation[] = [
        {
          id: 'val_1',
          task_title: 'Text Classification Task',
          annotator_name: 'Alice Johnson',
          decision: 'approved',
          timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
          quality_score: 4.8
        },
        {
          id: 'val_2', 
          task_title: 'Audio Transcription',
          annotator_name: 'Bob Smith',
          decision: 'needs_revision',
          timestamp: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString(),
          quality_score: 3.2
        },
        {
          id: 'val_3',
          task_title: 'Image Annotation',
          annotator_name: 'Carol Davis',
          decision: 'approved',
          timestamp: new Date(Date.now() - 6 * 60 * 60 * 1000).toISOString(),
          quality_score: 4.5
        }
      ];
      
      setRecentValidations(mockValidations);

    } catch (error) {
      console.error('Failed to load validator data:', error);
      setAlert({
        type: 'error',
        message: 'Failed to load validation queue'
      });
    } finally {
      setLoading(false);
    }
  }, [API_BASE_URL]);

  const getTaskIcon = (dataType: string) => {
    switch (dataType) {
      case 'text': return <Language />;
      case 'audio': return <Mic />;
      case 'image': return <Image />;
      case 'video': return <VideoLibrary />;
      default: return <RateReview />;
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': return 'error';
      case 'medium': return 'warning';
      case 'low': return 'success';
      default: return 'default';
    }
  };

  const handleStartValidation = (task: ValidationTask) => {
    setSelectedTask(task);
    setWorkspaceOpen(true);
  };

  const handleValidationComplete = () => {
    setWorkspaceOpen(false);
    setSelectedTask(null);
    loadValidatorData();
    setAlert({
      type: 'success',
      message: 'Validation completed successfully!'
    });
  };

  const renderStatsCards = () => (
    <Box display="flex" gap={3} flexWrap="wrap" sx={{ mb: 3 }}>
      <Card sx={{ flex: 1, minWidth: 200 }}>
        <CardContent>
          <Box display="flex" alignItems="center">
            <RateReview color="primary" sx={{ mr: 1 }} />
            <Box>
              <Typography color="textSecondary" gutterBottom>
                Pending Reviews
              </Typography>
              <Typography variant="h5">
                {stats.total_pending}
              </Typography>
            </Box>
          </Box>
        </CardContent>
      </Card>
      
      <Card sx={{ flex: 1, minWidth: 200 }}>
        <CardContent>
          <Box display="flex" alignItems="center">
            <CheckCircle color="success" sx={{ mr: 1 }} />
            <Box>
              <Typography color="textSecondary" gutterBottom>
                Completed Today
              </Typography>
              <Typography variant="h5">
                {stats.completed_today}
              </Typography>
            </Box>
          </Box>
        </CardContent>
      </Card>
      
      <Card sx={{ flex: 1, minWidth: 200 }}>
        <CardContent>
          <Box display="flex" alignItems="center">
            <TrendingUp color="info" sx={{ mr: 1 }} />
            <Box>
              <Typography color="textSecondary" gutterBottom>
                Accuracy Rate
              </Typography>
              <Typography variant="h5">
                {Math.round(stats.accuracy_rate)}%
              </Typography>
            </Box>
          </Box>
        </CardContent>
      </Card>
      
      <Card sx={{ flex: 1, minWidth: 200 }}>
        <CardContent>
          <Box display="flex" alignItems="center">
            <Star color="warning" sx={{ mr: 1 }} />
            <Box>
              <Typography color="textSecondary" gutterBottom>
                Consensus Rate
              </Typography>
              <Typography variant="h5">
                {Math.round(stats.consensus_rate)}%
              </Typography>
            </Box>
          </Box>
        </CardContent>
      </Card>
    </Box>
  );

  const renderValidationQueue = () => (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Validation Queue
        </Typography>
        
        {loading ? (
          <Box sx={{ width: '100%', mt: 2 }}>
            <LinearProgress />
          </Box>
        ) : validationTasks.length === 0 ? (
          <Box textAlign="center" py={4}>
            <RateReview sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
            <Typography variant="h6" color="text.secondary">
              No pending validations
            </Typography>
            <Typography color="text.secondary">
              All caught up! Great work.
            </Typography>
          </Box>
        ) : (
          <List>
            {validationTasks.map((task, index) => (
              <React.Fragment key={task.id}>
                <ListItem
                  secondaryAction={
                    <Box>
                      <Chip 
                        label={task.priority} 
                        color={getPriorityColor(task.priority)} 
                        size="small"
                        sx={{ mr: 1 }}
                      />
                      {task.requires_consensus && (
                        <Badge badgeContent="C" color="warning" sx={{ mr: 1 }}>
                          <Chip label="Consensus" size="small" />
                        </Badge>
                      )}
                      <IconButton 
                        edge="end" 
                        onClick={() => handleStartValidation(task)}
                        color="primary"
                      >
                        <Visibility />
                      </IconButton>
                    </Box>
                  }
                >
                  <ListItemIcon>
                    {getTaskIcon(task.data_type)}
                  </ListItemIcon>
                  <ListItemText
                    primary={task.title}
                    secondary={
                      <Box>
                        <Typography variant="body2" color="text.secondary">
                          Annotated by: {task.annotator_name}
                        </Typography>
                        <Box display="flex" alignItems="center" gap={1} mt={0.5}>
                          <Chip label={task.project_name} size="small" variant="outlined" />
                          <Chip label={task.task_type.replace('_', ' ')} size="small" />
                          <Box display="flex" alignItems="center">
                            <Schedule sx={{ fontSize: 16, mr: 0.5 }} />
                            <Typography variant="caption">
                              Submitted: {new Date(task.submitted_at).toLocaleDateString()}
                            </Typography>
                          </Box>
                        </Box>
                      </Box>
                    }
                  />
                </ListItem>
                {index < validationTasks.length - 1 && <Divider />}
              </React.Fragment>
            ))}
          </List>
        )}
      </CardContent>
    </Card>
  );

  const renderRecentValidations = () => (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Recent Validations
        </Typography>
        
        {recentValidations.length === 0 ? (
          <Box textAlign="center" py={2}>
            <Typography variant="body2" color="text.secondary">
              No recent validations
            </Typography>
          </Box>
        ) : (
          <List>
            {recentValidations.map((validation, index) => (
              <React.Fragment key={validation.id}>
                <ListItem>
                  <ListItemIcon>
                    {validation.decision === 'approved' ? (
                      <CheckCircle color="success" />
                    ) : validation.decision === 'rejected' ? (
                      <Visibility color="error" />
                    ) : (
                      <Schedule color="warning" />
                    )}
                  </ListItemIcon>
                  <ListItemText
                    primary={validation.task_title}
                    secondary={
                      <Box>
                        <Typography variant="caption" color="text.secondary">
                          by {validation.annotator_name} • {new Date(validation.timestamp).toLocaleTimeString()}
                        </Typography>
                        <Box display="flex" alignItems="center" gap={1} mt={0.5}>
                          <Chip 
                            label={validation.decision.replace('_', ' ')}
                            size="small" 
                            color={
                              validation.decision === 'approved' ? 'success' : 
                              validation.decision === 'rejected' ? 'error' : 'warning'
                            }
                          />
                          {validation.quality_score && (
                            <Chip 
                              label={`Score: ${validation.quality_score.toFixed(1)}`}
                              size="small" 
                              variant="outlined"
                            />
                          )}
                        </Box>
                      </Box>
                    }
                  />
                </ListItem>
                {index < recentValidations.length - 1 && <Divider />}
              </React.Fragment>
            ))}
          </List>
        )}
      </CardContent>
    </Card>
  );

  const renderProjectValidation = () => (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Project Validation Status
        </Typography>
        
        {projects.length === 0 ? (
          <Box textAlign="center" py={2}>
            <Typography variant="body2" color="text.secondary">
              No projects available
            </Typography>
          </Box>
        ) : (
          <List>
            {projects.slice(0, 3).map((project, index) => (
              <React.Fragment key={project.id}>
                <ListItem>
                  <ListItemText
                    primary={project.title}
                    secondary={
                      <Box>
                        <Typography variant="body2" color="text.secondary" paragraph>
                          {project.description}
                        </Typography>
                        <Box display="flex" alignItems="center" gap={1} mb={1}>
                          <Chip label={project.status} size="small" color="primary" />
                          {project.data_types.map(type => (
                            <Chip key={type} label={type} size="small" variant="outlined" />
                          ))}
                        </Box>
                        <Box>
                          <Typography variant="caption" color="text.secondary">
                            Validation Progress: {Math.round(project.validation_progress || 0)}%
                          </Typography>
                          <LinearProgress 
                            variant="determinate" 
                            value={project.validation_progress || 0} 
                            sx={{ mt: 0.5 }}
                          />
                        </Box>
                      </Box>
                    }
                  />
                </ListItem>
                {index < Math.min(projects.length - 1, 2) && <Divider />}
              </React.Fragment>
            ))}
          </List>
        )}
      </CardContent>
    </Card>
  );

  return (
    <DashboardLayout
      title="Validator Dashboard"
      subtitle={`Quality control center for ${user?.fname || user?.username}`}
      showAlert={alert ? {
        ...alert,
        onClose: () => setAlert(null)
      } : undefined}
    >
      {renderStatsCards()}
      
      <Box display="flex" gap={3} sx={{ mb: 3 }}>
        <Box flex={2}>
          {renderValidationQueue()}
        </Box>
        <Box flex={1}>
          <Box display="flex" flexDirection="column" gap={3}>
            {renderRecentValidations()}
            {renderProjectValidation()}
          </Box>
        </Box>
      </Box>

      {/* Validation Workspace Dialog */}
      <Dialog 
        open={workspaceOpen} 
        onClose={() => setWorkspaceOpen(false)}
        maxWidth="xl"
        fullWidth
        PaperProps={{
          sx: { height: '95vh' }
        }}
      >
        <DialogTitle>
          Validating: {selectedTask?.title}
        </DialogTitle>
        <DialogContent sx={{ p: 0 }}>
          {selectedTask && (
            <ValidationWorkspace 
              task={selectedTask}
              onComplete={handleValidationComplete}
              onCancel={() => setWorkspaceOpen(false)}
            />
          )}
        </DialogContent>
      </Dialog>
    </DashboardLayout>
  );
};

export default ValidatorDashboard;
