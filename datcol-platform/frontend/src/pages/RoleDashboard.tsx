import React from 'react';
import {
  Box,
  Container,
  Paper,
  Typography,
  Card,
  CardContent,
  Button,
  Stack,
  Chip,
  IconButton,
} from '@mui/material';
import {
  Work,
  Assignment,
  CheckCircle,
  PendingActions,
  TextFields,
  People,
  Add,
  Analytics,
  Edit,
  Delete,
  Logout,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { UserRole } from '../types';

interface Project {
  id: string;
  name: string;
  description: string;
  status: 'active' | 'completed' | 'draft';
  assignedAnnotators: number;
  totalSamples: number;
  completedSamples: number;
  createdAt: string;
}

const RoleDashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  // Helper functions for role checking
  const isAdmin = user?.role?.includes(UserRole.ADMIN) ?? false;
  const isAnnotator = user?.role?.includes(UserRole.ANNOTATOR) ?? false;
  const isValidator = user?.role?.includes(UserRole.VALIDATOR) ?? false;

  // Redirect admin users to admin dashboard
  React.useEffect(() => {
    if (isAdmin) {
      navigate('/admin');
    }
  }, [isAdmin, navigate]);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  // Get primary role for display
  const getPrimaryRole = () => {
    if (isAdmin) return 'admin';
    if (isValidator) return 'validator';
    if (isAnnotator) return 'annotator';
    return 'user';
  };

  const primaryRole = getPrimaryRole();

  // Mock data - replace with actual API calls
  const projects: Project[] = [
    {
      id: '68b6d7faa64e96e35adb6647',
      name: 'Text Sentiment Analysis Project',
      description: 'Analyze sentiment in customer reviews',
      status: 'active',
      assignedAnnotators: 3,
      totalSamples: 5,
      completedSamples: 0,
      createdAt: '2025-09-02'
    }
  ];

  const stats = {
    totalProjects: projects.length,
    completedTasks: 0,
    pendingTasks: 5,
    totalAnnotations: 0,
  };

  const StatCard = ({ title, value, icon, color }: any) => (
    <Card sx={{ minWidth: 200, textAlign: 'center' }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box>
            <Typography color="textSecondary" gutterBottom variant="overline">
              {title}
            </Typography>
            <Typography variant="h4" component="div">
              {value}
            </Typography>
          </Box>
          <Box sx={{ color: color }}>
            {icon}
          </Box>
        </Box>
      </CardContent>
    </Card>
  );

  const ProjectCard = ({ project }: { project: Project }) => {
    const progress = (project.completedSamples / project.totalSamples) * 100;
    
    return (
      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
            <Box>
              <Typography variant="h6" gutterBottom>
                {project.name}
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                {project.description}
              </Typography>
              <Stack direction="row" spacing={1} sx={{ mb: 2 }}>
                <Chip 
                  label={project.status} 
                  color={project.status === 'active' ? 'success' : 'default'} 
                  size="small" 
                />
                <Chip 
                  label={`${project.assignedAnnotators} annotators`} 
                  variant="outlined" 
                  size="small" 
                />
              </Stack>
            </Box>
            {isAdmin && (
              <Box>
                <IconButton size="small" onClick={() => navigate(`/projects/${project.id}/edit`)}>
                  <Edit />
                </IconButton>
                <IconButton size="small" color="error">
                  <Delete />
                </IconButton>
              </Box>
            )}
          </Box>

          <Box sx={{ mb: 2 }}>
            <Typography variant="body2" sx={{ mb: 1 }}>
              Progress: {project.completedSamples}/{project.totalSamples} samples ({Math.round(progress)}%)
            </Typography>
            <Box sx={{ width: '100%', bgcolor: 'grey.200', borderRadius: 1, height: 8 }}>
              <Box sx={{ width: `${progress}%`, bgcolor: 'primary.main', height: '100%', borderRadius: 1 }} />
            </Box>
          </Box>

          <Stack direction="row" spacing={1}>
            {(isAnnotator || isValidator) && (
              <Button
                variant="contained"
                startIcon={<TextFields />}
                onClick={() => navigate(`/annotate/text/${project.id}`)}
                size="small"
              >
                {isAnnotator ? 'Start Annotating' : 'Start Validation'}
              </Button>
            )}
            {isAdmin && (
              <>
                <Button
                  variant="outlined"
                  startIcon={<Analytics />}
                  onClick={() => navigate(`/projects/${project.id}/analytics`)}
                  size="small"
                >
                  View Analytics
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<People />}
                  onClick={() => navigate(`/projects/${project.id}/assign`)}
                  size="small"
                >
                  Manage Annotators
                </Button>
              </>
            )}
          </Stack>
        </CardContent>
      </Card>
    );
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
          <Box>
            <Typography variant="h4" component="h1" gutterBottom>
              {primaryRole === 'admin' ? 'Admin Dashboard' : 
               primaryRole === 'validator' ? 'Validator Dashboard' : 
               'Annotator Dashboard'}
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Welcome back, {user?.username}! 
              {isAdmin && ' Manage your annotation projects and team.'}
              {isAnnotator && ' Continue your annotation tasks.'}
              {isValidator && ' Review and validate annotations.'}
            </Typography>
          </Box>
          <Stack direction="row" spacing={2} alignItems="center">
            {isAdmin && (
              <Button
                variant="contained"
                startIcon={<Add />}
                onClick={() => navigate('/projects/create')}
                size="large"
              >
                Create Project
              </Button>
            )}
            <Button
              variant="outlined"
              color="error"
              startIcon={<Logout />}
              onClick={handleLogout}
            >
              Logout
            </Button>
          </Stack>
        </Box>
      </Box>

      {/* Stats Cards */}
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={3} sx={{ mb: 4 }}>
        <StatCard
          title={isAdmin ? "Total Projects" : "Assigned Projects"}
          value={stats.totalProjects}
          icon={<Work fontSize="large" />}
          color="primary.main"
        />
        <StatCard
          title="Completed Tasks"
          value={stats.completedTasks}
          icon={<CheckCircle fontSize="large" />}
          color="success.main"
        />
        <StatCard
          title="Pending Tasks"
          value={stats.pendingTasks}
          icon={<PendingActions fontSize="large" />}
          color="warning.main"
        />
        <StatCard
          title="Total Annotations"
          value={stats.totalAnnotations}
          icon={<Assignment fontSize="large" />}
          color="info.main"
        />
      </Stack>

      {/* Projects Section */}
      <Paper sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h6">
            {isAdmin ? 'All Projects' : 'Your Projects'}
          </Typography>
          {isAdmin && (
            <Button
              startIcon={<Add />}
              onClick={() => navigate('/projects/create')}
            >
              Add New Project
            </Button>
          )}
        </Box>

        {projects.length > 0 ? (
          projects.map((project) => (
            <ProjectCard key={project.id} project={project} />
          ))
        ) : (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <Typography variant="body1" color="text.secondary">
              {isAdmin ? 'No projects created yet.' : 'No projects assigned to you yet.'}
            </Typography>
            {isAdmin && (
              <Button
                variant="contained"
                startIcon={<Add />}
                onClick={() => navigate('/projects/create')}
                sx={{ mt: 2 }}
              >
                Create Your First Project
              </Button>
            )}
          </Box>
        )}
      </Paper>

      {/* Quick Actions for Annotators/Validators */}
      {(isAnnotator || isValidator) && (
        <Paper sx={{ p: 3, mt: 3 }}>
          <Typography variant="h6" gutterBottom>
            Quick Actions
          </Typography>
          <Stack direction="row" spacing={2}>
            <Button
              variant="contained"
              startIcon={<TextFields />}
              onClick={() => navigate('/annotate/text')}
            >
              Start Text Annotation
            </Button>
            <Button
              variant="outlined"
              startIcon={<Assignment />}
              onClick={() => navigate('/tasks')}
            >
              View All Tasks
            </Button>
          </Stack>
        </Paper>
      )}
    </Container>
  );
};

export default RoleDashboard;
