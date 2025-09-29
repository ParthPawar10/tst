import React, { useState, useEffect } from 'react';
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
  TrendingUp,
  TextFields,
  Logout,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Layout from '../components/Layout';

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [stats, setStats] = useState({
    totalProjects: 0,
    completedTasks: 0,
    pendingTasks: 0,
    totalAnnotations: 0,
  });

  useEffect(() => {
    setStats({
      totalProjects: 12,
      completedTasks: 156,
      pendingTasks: 24,
      totalAnnotations: 1249,
    });
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login');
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

  const QuickActionButton = ({ label, icon, onClick }: any) => (
    <Button
      variant="outlined"
      startIcon={icon}
      onClick={onClick}
      sx={{ mb: 1, width: '100%', justifyContent: 'flex-start' }}
    >
      {label}
    </Button>
  );

  return (
    <Layout>
      <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
        <Box sx={{ mb: 4 }}>
          <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
            <Box>
              <Typography variant="h4" component="h1" gutterBottom>
                Dashboard
              </Typography>
              <Typography variant="body1" color="text.secondary">
                Welcome back, {user?.username}! Here's what's happening with your projects.
              </Typography>
            </Box>
            <Button
              variant="outlined"
              color="error"
              startIcon={<Logout />}
              onClick={handleLogout}
              sx={{ mt: 1 }}
            >
              Logout
            </Button>
          </Stack>
        </Box>

        {/* Stats Cards */}
        <Stack direction={{ xs: 'column', sm: 'row' }} spacing={3} sx={{ mb: 4 }}>
          <StatCard
            title="Total Projects"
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

        <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
          {/* Weekly Progress */}
          <Box sx={{ flex: 2 }}>
            <Paper sx={{ p: 3 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <TrendingUp sx={{ mr: 1, color: 'primary.main' }} />
                <Typography variant="h6">
                  Weekly Progress
                </Typography>
              </Box>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
                Your annotation progress this week
              </Typography>
              
              <Stack spacing={2}>
                <Box>
                  <Typography variant="body2" sx={{ mb: 1 }}>
                    Text Classification: 85% Complete
                  </Typography>
                  <Box sx={{ width: '100%', bgcolor: 'grey.200', borderRadius: 1, height: 8 }}>
                    <Box sx={{ width: '85%', bgcolor: 'primary.main', height: '100%', borderRadius: 1 }} />
                  </Box>
                </Box>
                <Box>
                  <Typography variant="body2" sx={{ mb: 1 }}>
                    Named Entity Recognition: 60% Complete
                  </Typography>
                  <Box sx={{ width: '100%', bgcolor: 'grey.200', borderRadius: 1, height: 8 }}>
                    <Box sx={{ width: '60%', bgcolor: 'success.main', height: '100%', borderRadius: 1 }} />
                  </Box>
                </Box>
                <Box>
                  <Typography variant="body2" sx={{ mb: 1 }}>
                    Sentiment Analysis: 40% Complete
                  </Typography>
                  <Box sx={{ width: '100%', bgcolor: 'grey.200', borderRadius: 1, height: 8 }}>
                    <Box sx={{ width: '40%', bgcolor: 'warning.main', height: '100%', borderRadius: 1 }} />
                  </Box>
                </Box>
              </Stack>
            </Paper>
          </Box>

          {/* Quick Actions */}
          <Box sx={{ flex: 1 }}>
            <Paper sx={{ p: 3, mb: 3 }}>
              <Typography variant="h6" gutterBottom>
                Quick Actions
              </Typography>
              <Stack spacing={1}>
                <QuickActionButton
                  label="Start Text Annotation"
                  icon={<TextFields />}
                  onClick={() => navigate('/annotate/text')}
                />
                <QuickActionButton
                  label="Create New Project"
                  icon={<Work />}
                  onClick={() => {}}
                />
                <QuickActionButton
                  label="View All Tasks"
                  icon={<Assignment />}
                  onClick={() => {}}
                />
                <QuickActionButton
                  label="Upload Data"
                  icon={<TrendingUp />}
                  onClick={() => {}}
                />
                <QuickActionButton
                  label="Settings"
                  icon={<CheckCircle />}
                  onClick={() => {}}
                />
              </Stack>
            </Paper>

            {/* Recent Activity */}
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Recent Activity
              </Typography>
              <Stack spacing={2}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Chip label="Completed" color="success" size="small" />
                  <Typography variant="body2">
                    Text Classification Task #123
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Chip label="In Progress" color="primary" size="small" />
                  <Typography variant="body2">
                    NER Annotation Project
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Chip label="Pending" color="warning" size="small" />
                  <Typography variant="body2">
                    Sentiment Analysis Review
                  </Typography>
                </Box>
              </Stack>
            </Paper>
          </Box>
        </Stack>
      </Container>
    </Layout>
  );
};

export default Dashboard;
