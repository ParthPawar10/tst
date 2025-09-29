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
  Tabs,
  Tab,
  Badge,
  Button
} from '@mui/material';
import {
  Assignment,
  PlayArrow,
  CheckCircle,
  Schedule,
  Star,
  TrendingUp,
  Language,
  Mic,
  Image,
  VideoLibrary,
  Layers,
  CheckBox,
  Close,
  AccessTime
} from '@mui/icons-material';
import DashboardLayout from '../shared/layouts/DashboardLayout';
import { useAuth } from '../../context/AuthContext';

interface TaskStats {
  total_assigned: number;
  completed: number;
  in_progress: number;
  pending: number;
  completion_rate: number;
  average_quality_score: number;
}

interface TaskAssignment {
  id: string;
  assignment_type: string;
  status: string;
  assigned_at: string;
  deadline?: string;
  task: {
    id: string;
    title: string;
    description: string;
    task_type: string;
    priority: string;
    estimated_time?: number;
    instructions?: string;
  };
  project: {
    id: string;
    title: string;
    description: string;
  };
}

interface TasksByType {
  text: TaskAssignment[];
  image: TaskAssignment[];
  audio: TaskAssignment[];
  video: TaskAssignment[];
}

const AnnotatorDashboard: React.FC = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [tasksByType, setTasksByType] = useState<TasksByType>({
    text: [],
    image: [],
    audio: [],
    video: []
  });
  const [stats, setStats] = useState<TaskStats>({
    total_assigned: 0,
    completed: 0,
    in_progress: 0,
    pending: 0,
    completion_rate: 0,
    average_quality_score: 0
  });
  const [selectedTab, setSelectedTab] = useState(0);
  const [selectedTask, setSelectedTask] = useState<TaskAssignment | null>(null);
  const [taskDetailOpen, setTaskDetailOpen] = useState(false);
  const [alert, setAlert] = useState<{
    type: 'success' | 'error' | 'warning' | 'info';
    message: string;
  } | null>(null);

  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001/api/v1';
  const taskTypes = ['text', 'image', 'audio', 'video'];

  useEffect(() => {
    loadAnnotatorData();
  }, []);

  const loadAnnotatorData = useCallback(async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      
      // Load tasks for each type
      const tasksByTypeData: TasksByType = {
        text: [],
        image: [],
        audio: [],
        video: []
      };

      let allTasks: TaskAssignment[] = [];

      for (const type of taskTypes) {
        try {
          const response = await fetch(`${API_BASE_URL}/tasks/my-assignments/${type}`, {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json'
            }
          });

          if (response.ok) {
            const data = await response.json();
            tasksByTypeData[type as keyof TasksByType] = data.assignments || [];
            allTasks = [...allTasks, ...(data.assignments || [])];
          }
        } catch (error) {
          console.error(`Failed to load ${type} tasks:`, error);
        }
      }

      setTasksByType(tasksByTypeData);

      // Calculate stats from all tasks
      const calculatedStats = {
        total_assigned: allTasks.length,
        completed: allTasks.filter(t => t.status === 'completed').length,
        in_progress: allTasks.filter(t => t.status === 'in_progress').length,
        pending: allTasks.filter(t => t.status === 'assigned' || t.status === 'pending').length,
        completion_rate: allTasks.length > 0 ? 
          (allTasks.filter(t => t.status === 'completed').length / allTasks.length) * 100 : 0,
        average_quality_score: 4.2 // Mock value for now
      };
      setStats(calculatedStats);

    } catch (error) {
      console.error('Failed to load annotator data:', error);
      setAlert({
        type: 'error',
        message: 'Failed to load dashboard data'
      });
    } finally {
      setLoading(false);
    }
  }, [API_BASE_URL]);

  const getTaskTypeIcon = (type: string) => {
    switch (type) {
      case 'text': return <Language />;
      case 'image': return <Image />;
      case 'audio': return <Mic />;
      case 'video': return <VideoLibrary />;
      default: return <Assignment />;
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': case 'urgent': return 'error';
      case 'medium': return 'warning';
      case 'low': return 'success';
      default: return 'default';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'success';
      case 'in_progress': return 'info';
      case 'assigned': return 'warning';
      case 'rejected': return 'error';
      default: return 'default';
    }
  };

  const handleAcceptTask = async (assignment: TaskAssignment) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE_URL}/tasks/assignments/${assignment.id}/accept`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        setAlert({
          type: 'success',
          message: 'Task accepted successfully!'
        });
        loadAnnotatorData(); // Refresh data
      } else {
        throw new Error('Failed to accept task');
      }
    } catch (error) {
      setAlert({
        type: 'error',
        message: 'Failed to accept task'
      });
    }
  };

  const handleRejectTask = async (assignment: TaskAssignment) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE_URL}/tasks/assignments/${assignment.id}/reject`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          reason: 'Not suitable for my skills'
        })
      });

      if (response.ok) {
        setAlert({
          type: 'info',
          message: 'Task rejected'
        });
        loadAnnotatorData(); // Refresh data
      } else {
        throw new Error('Failed to reject task');
      }
    } catch (error) {
      setAlert({
        type: 'error',
        message: 'Failed to reject task'
      });
    }
  };

  const handleStartTask = async (assignment: TaskAssignment) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE_URL}/tasks/assignments/${assignment.id}/start`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        setAlert({
          type: 'success',
          message: 'Task started! You can now work on it.'
        });
        loadAnnotatorData(); // Refresh data
      } else {
        throw new Error('Failed to start task');
      }
    } catch (error) {
      setAlert({
        type: 'error',
        message: 'Failed to start task'
      });
    }
  };

  const renderStatsCards = () => (
    <Box display="flex" gap={3} flexWrap="wrap" sx={{ mb: 3 }}>
      <Card sx={{ flex: 1, minWidth: 200 }}>
        <CardContent>
          <Box display="flex" alignItems="center">
            <Assignment color="primary" sx={{ mr: 1 }} />
            <Box>
              <Typography color="textSecondary" gutterBottom>
                Total Assigned
              </Typography>
              <Typography variant="h5">
                {stats.total_assigned}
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
                Completed
              </Typography>
              <Typography variant="h5">
                {stats.completed}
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
                Completion Rate
              </Typography>
              <Typography variant="h5">
                {Math.round(stats.completion_rate)}%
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
                Quality Score
              </Typography>
              <Typography variant="h5">
                {stats.average_quality_score.toFixed(1)}
              </Typography>
            </Box>
          </Box>
        </CardContent>
      </Card>
    </Box>
  );

  const renderTaskList = (tasks: TaskAssignment[], taskType: string) => (
    <Box>
      {loading ? (
        <Box sx={{ width: '100%', mt: 2 }}>
          <LinearProgress />
        </Box>
      ) : tasks.length === 0 ? (
        <Box textAlign="center" py={4}>
          {getTaskTypeIcon(taskType)}
          <Typography variant="h6" color="text.secondary" sx={{ mt: 1 }}>
            No {taskType} tasks assigned
          </Typography>
          <Typography color="text.secondary">
            Check back later for new assignments
          </Typography>
        </Box>
      ) : (
        <List>
          {tasks.map((assignment, index) => (
            <React.Fragment key={assignment.id}>
              <ListItem
                sx={{
                  border: '1px solid',
                  borderColor: 'divider',
                  borderRadius: 1,
                  mb: 1,
                  backgroundColor: assignment.assignment_type === 'bound' ? 'action.hover' : 'background.paper'
                }}
              >
                <ListItemIcon>
                  {getTaskTypeIcon(taskType)}
                </ListItemIcon>
                <ListItemText
                  primary={
                    <Box display="flex" alignItems="center" gap={1}>
                      <Typography variant="h6">
                        {assignment.task.title}
                      </Typography>
                      <Chip 
                        label={assignment.assignment_type} 
                        size="small"
                        color={assignment.assignment_type === 'bound' ? 'error' : 'info'}
                      />
                      <Chip 
                        label={assignment.status} 
                        size="small"
                        color={getStatusColor(assignment.status)}
                      />
                      <Chip 
                        label={assignment.task.priority} 
                        color={getPriorityColor(assignment.task.priority)} 
                        size="small"
                      />
                    </Box>
                  }
                  secondary={
                    <Box sx={{ mt: 1 }}>
                      <Typography variant="body2" color="text.secondary">
                        {assignment.task.description}
                      </Typography>
                      <Box display="flex" alignItems="center" gap={1} mt={1}>
                        <Chip label={assignment.project.title} size="small" variant="outlined" />
                        <Chip label={assignment.task.task_type.replace('_', ' ')} size="small" />
                        {assignment.task.estimated_time && (
                          <Box display="flex" alignItems="center">
                            <AccessTime sx={{ fontSize: 16, mr: 0.5 }} />
                            <Typography variant="caption">
                              ~{assignment.task.estimated_time} min
                            </Typography>
                          </Box>
                        )}
                        {assignment.deadline && (
                          <Box display="flex" alignItems="center">
                            <Schedule sx={{ fontSize: 16, mr: 0.5 }} />
                            <Typography variant="caption">
                              Due: {new Date(assignment.deadline).toLocaleDateString()}
                            </Typography>
                          </Box>
                        )}
                      </Box>
                    </Box>
                  }
                />
                <Box display="flex" flexDirection="column" gap={1}>
                  <Button
                    size="small"
                    variant="outlined"
                    onClick={() => {
                      setSelectedTask(assignment);
                      setTaskDetailOpen(true);
                    }}
                  >
                    View Details
                  </Button>
                  
                  {assignment.status === 'assigned' && assignment.assignment_type === 'freelance' && (
                    <Box display="flex" gap={1}>
                      <Button
                        size="small"
                        variant="contained"
                        color="success"
                        startIcon={<CheckBox />}
                        onClick={() => handleAcceptTask(assignment)}
                      >
                        Accept
                      </Button>
                      <Button
                        size="small"
                        variant="outlined"
                        color="error"
                        startIcon={<Close />}
                        onClick={() => handleRejectTask(assignment)}
                      >
                        Reject
                      </Button>
                    </Box>
                  )}
                  
                  {(assignment.status === 'assigned' && assignment.assignment_type === 'bound') ||
                   (assignment.status === 'accepted') && (
                    <Button
                      size="small"
                      variant="contained"
                      color="primary"
                      startIcon={<PlayArrow />}
                      onClick={() => handleStartTask(assignment)}
                    >
                      Start Task
                    </Button>
                  )}
                  
                  {assignment.status === 'in_progress' && (
                    <Button
                      size="small"
                      variant="contained"
                      color="info"
                      onClick={() => {
                        // Navigate to task workspace
                        setAlert({
                          type: 'info',
                          message: 'Opening task workspace...'
                        });
                      }}
                    >
                      Continue
                    </Button>
                  )}
                </Box>
              </ListItem>
            </React.Fragment>
          ))}
        </List>
      )}
    </Box>
  );

  const currentTaskType = taskTypes[selectedTab];
  const currentTasks = tasksByType[currentTaskType as keyof TasksByType];

  return (
    <DashboardLayout
      title="Annotator Dashboard"
      subtitle={`Welcome back, ${user?.fname || user?.username}! Ready to work on some tasks?`}
      showAlert={alert ? {
        ...alert,
        onClose: () => setAlert(null)
      } : undefined}
    >
      {renderStatsCards()}
      
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            My Task Assignments
          </Typography>
          
          <Tabs 
            value={selectedTab} 
            onChange={(_, newValue) => setSelectedTab(newValue)}
            sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}
          >
            {taskTypes.map((type, index) => (
              <Tab 
                key={type}
                label={
                  <Badge 
                    badgeContent={tasksByType[type as keyof TasksByType].length} 
                    color="primary"
                  >
                    <Box display="flex" alignItems="center" gap={1}>
                      {getTaskTypeIcon(type)}
                      <Typography variant="inherit">
                        {type.charAt(0).toUpperCase() + type.slice(1)} Tasks
                      </Typography>
                    </Box>
                  </Badge>
                }
              />
            ))}
          </Tabs>
          
          {renderTaskList(currentTasks, currentTaskType)}
        </CardContent>
      </Card>

      {/* Task Detail Dialog */}
      <Dialog 
        open={taskDetailOpen} 
        onClose={() => setTaskDetailOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          Task Details: {selectedTask?.task.title}
        </DialogTitle>
        <DialogContent>
          {selectedTask && (
            <Box>
              <Typography variant="h6" gutterBottom>
                Description
              </Typography>
              <Typography paragraph>
                {selectedTask.task.description}
              </Typography>
              
              {selectedTask.task.instructions && (
                <>
                  <Typography variant="h6" gutterBottom>
                    Instructions
                  </Typography>
                  <Typography paragraph>
                    {selectedTask.task.instructions}
                  </Typography>
                </>
              )}
              
              <Typography variant="h6" gutterBottom>
                Project Information
              </Typography>
              <Typography paragraph>
                <strong>Project:</strong> {selectedTask.project.title}
              </Typography>
              <Typography paragraph>
                {selectedTask.project.description}
              </Typography>
              
              <Box display="flex" gap={1} flexWrap="wrap" mt={2}>
                <Chip label={`Type: ${selectedTask.task.task_type}`} />
                <Chip label={`Priority: ${selectedTask.task.priority}`} color={getPriorityColor(selectedTask.task.priority)} />
                <Chip label={`Assignment: ${selectedTask.assignment_type}`} color={selectedTask.assignment_type === 'bound' ? 'error' : 'info'} />
                <Chip label={`Status: ${selectedTask.status}`} color={getStatusColor(selectedTask.status)} />
                {selectedTask.task.estimated_time && (
                  <Chip label={`Est. Time: ${selectedTask.task.estimated_time} min`} />
                )}
              </Box>
            </Box>
          )}
        </DialogContent>
      </Dialog>
    </DashboardLayout>
  );
};

export default AnnotatorDashboard;
