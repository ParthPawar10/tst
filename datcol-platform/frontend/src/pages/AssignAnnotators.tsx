import React, { useState, useEffect } from 'react';
import {
  Container,
  Paper,
  Typography,
  Box,
  Stack,
  Card,
  CardContent,
  Button,
  Chip,
  Avatar,
  List,
  ListItem,
  ListItemAvatar,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Alert,
} from '@mui/material';
import {
  ArrowBack,
  Person,
  Add,
  Remove,
  Email,
  Assignment,
} from '@mui/icons-material';
import { useNavigate, useParams } from 'react-router-dom';
import Layout from '../components/Layout';
import { UserRole } from '../types';

interface User {
  id: string;
  username: string;
  email: string;
  fname: string;
  lname: string;
  role: UserRole[];
  is_active: boolean;
}

interface ProjectAssignment {
  user_id: string;
  role: 'annotator' | 'validator';
  assigned_at: string;
  is_active: boolean;
}

const AssignAnnotators: React.FC = () => {
  const navigate = useNavigate();
  const { projectId } = useParams();
  
  const [project, setProject] = useState<any>(null);
  const [allUsers, setAllUsers] = useState<User[]>([]);
  const [assignments, setAssignments] = useState<ProjectAssignment[]>([]);
  const [openDialog, setOpenDialog] = useState(false);
  const [selectedUser, setSelectedUser] = useState<string>('');
  const [selectedRole, setSelectedRole] = useState<'annotator' | 'validator'>('annotator');

  // Mock data - replace with API calls
  useEffect(() => {
    // Mock project data
    setProject({
      id: projectId,
      name: 'Text Sentiment Analysis Project',
      description: 'Analyze sentiment in customer reviews',
    });

    // Mock users data - these should come from your backend
    setAllUsers([
      {
        id: '1',
        username: 'annotator1',
        email: 'ann1@example.com',
        fname: 'Alice',
        lname: 'Johnson',
        role: [UserRole.ANNOTATOR],
        is_active: true,
      },
      {
        id: '2',
        username: 'annotator2',
        email: 'ann2@example.com',
        fname: 'Bob',
        lname: 'Smith',
        role: [UserRole.ANNOTATOR],
        is_active: true,
      },
      {
        id: '3',
        username: 'validator1',
        email: 'val1@example.com',
        fname: 'Carol',
        lname: 'Davis',
        role: [UserRole.VALIDATOR],
        is_active: true,
      },
      {
        id: '4',
        username: 'admin',
        email: 'admin@example.com',
        fname: 'David',
        lname: 'Wilson',
        role: [UserRole.ADMIN],
        is_active: true,
      },
    ]);

    // Mock current assignments
    setAssignments([
      {
        user_id: '1',
        role: 'annotator',
        assigned_at: '2025-09-01',
        is_active: true,
      },
      {
        user_id: '3',
        role: 'validator',
        assigned_at: '2025-09-01',
        is_active: true,
      },
    ]);
  }, [projectId]);

  const assignedUserIds = assignments.map(a => a.user_id);
  const availableUsers = allUsers.filter(user => 
    !assignedUserIds.includes(user.id) && 
    (user.role.includes(UserRole.ANNOTATOR) || user.role.includes(UserRole.VALIDATOR))
  );
  const assignedUsers = allUsers.filter(user => assignedUserIds.includes(user.id));

  const getUserAssignment = (userId: string) => {
    return assignments.find(a => a.user_id === userId);
  };

  const handleAssignUser = async () => {
    if (!selectedUser) return;

    try {
      // Mock API call - replace with actual implementation
      const newAssignment: ProjectAssignment = {
        user_id: selectedUser,
        role: selectedRole,
        assigned_at: new Date().toISOString(),
        is_active: true,
      };

      setAssignments(prev => [...prev, newAssignment]);
      setOpenDialog(false);
      setSelectedUser('');
    } catch (error) {
      console.error('Error assigning user:', error);
    }
  };

  const handleUnassignUser = async (userId: string) => {
    try {
      // Mock API call - replace with actual implementation
      setAssignments(prev => prev.filter(a => a.user_id !== userId));
    } catch (error) {
      console.error('Error unassigning user:', error);
    }
  };

  const getAvailableUsersForRole = (role: 'annotator' | 'validator') => {
    return availableUsers.filter(user => 
      role === 'annotator' 
        ? user.role.includes(UserRole.ANNOTATOR)
        : user.role.includes(UserRole.VALIDATOR)
    );
  };

  return (
    <Layout>
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 4 }}>
          <Button
            startIcon={<ArrowBack />}
            onClick={() => navigate('/dashboard')}
            sx={{ mr: 2 }}
          >
            Back to Dashboard
          </Button>
          <Box>
            <Typography variant="h4">Manage Project Team</Typography>
            {project && (
              <Typography variant="body1" color="text.secondary">
                {project.name}
              </Typography>
            )}
          </Box>
        </Box>

        <Stack spacing={4}>
          {/* Current Assignments */}
          <Paper sx={{ p: 3 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
              <Typography variant="h5">Current Team</Typography>
              <Button
                variant="contained"
                startIcon={<Add />}
                onClick={() => setOpenDialog(true)}
              >
                Assign User
              </Button>
            </Box>

            {assignedUsers.length === 0 ? (
              <Alert severity="info">
                No users assigned to this project yet. Click "Assign User" to get started.
              </Alert>
            ) : (
              <List>
                {assignedUsers.map((user) => {
                  const assignment = getUserAssignment(user.id);
                  return (
                    <ListItem key={user.id}>
                      <ListItemAvatar>
                        <Avatar>
                          <Person />
                        </Avatar>
                      </ListItemAvatar>
                      <ListItemText
                        primary={`${user.fname} ${user.lname}`}
                        secondary={
                          <Stack direction="row" spacing={1} alignItems="center">
                            <Typography variant="body2">{user.email}</Typography>
                            <Chip
                              label={assignment?.role}
                              size="small"
                              color={assignment?.role === 'annotator' ? 'primary' : 'secondary'}
                            />
                          </Stack>
                        }
                      />
                      <ListItemSecondaryAction>
                        <IconButton
                          edge="end"
                          color="error"
                          onClick={() => handleUnassignUser(user.id)}
                        >
                          <Remove />
                        </IconButton>
                      </ListItemSecondaryAction>
                    </ListItem>
                  );
                })}
              </List>
            )}
          </Paper>

          {/* Team Statistics */}
          <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
            <Card sx={{ flex: 1 }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Assignment sx={{ mr: 1, color: 'primary.main' }} />
                  <Typography variant="h6">Annotators</Typography>
                </Box>
                <Typography variant="h3" color="primary.main">
                  {assignments.filter(a => a.role === 'annotator').length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Users assigned as annotators
                </Typography>
              </CardContent>
            </Card>

            <Card sx={{ flex: 1 }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Assignment sx={{ mr: 1, color: 'secondary.main' }} />
                  <Typography variant="h6">Validators</Typography>
                </Box>
                <Typography variant="h3" color="secondary.main">
                  {assignments.filter(a => a.role === 'validator').length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Users assigned as validators
                </Typography>
              </CardContent>
            </Card>
          </Stack>

          {/* Available Users */}
          <Paper sx={{ p: 3 }}>
            <Typography variant="h5" gutterBottom>Available Users</Typography>
            
            {availableUsers.length === 0 ? (
              <Alert severity="info">
                All eligible users are already assigned to this project.
              </Alert>
            ) : (
              <List>
                {availableUsers.map((user) => (
                  <ListItem key={user.id}>
                    <ListItemAvatar>
                      <Avatar>
                        <Person />
                      </Avatar>
                    </ListItemAvatar>
                    <ListItemText
                      primary={`${user.fname} ${user.lname}`}
                      secondary={
                        <Stack direction="row" spacing={1} alignItems="center">
                          <Email fontSize="small" />
                          <Typography variant="body2">{user.email}</Typography>
                          <Stack direction="row" spacing={0.5}>
                            {user.role.map(role => (
                              <Chip
                                key={role}
                                label={role}
                                size="small"
                                variant="outlined"
                              />
                            ))}
                          </Stack>
                        </Stack>
                      }
                    />
                  </ListItem>
                ))}
              </List>
            )}
          </Paper>
        </Stack>

        {/* Assign User Dialog */}
        <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="sm" fullWidth>
          <DialogTitle>Assign User to Project</DialogTitle>
          <DialogContent>
            <Stack spacing={3} sx={{ mt: 2 }}>
              <FormControl fullWidth>
                <InputLabel>Role</InputLabel>
                <Select
                  value={selectedRole}
                  onChange={(e) => setSelectedRole(e.target.value as 'annotator' | 'validator')}
                >
                  <MenuItem value="annotator">Annotator</MenuItem>
                  <MenuItem value="validator">Validator</MenuItem>
                </Select>
              </FormControl>

              <FormControl fullWidth>
                <InputLabel>User</InputLabel>
                <Select
                  value={selectedUser}
                  onChange={(e) => setSelectedUser(e.target.value)}
                >
                  {getAvailableUsersForRole(selectedRole).map((user) => (
                    <MenuItem key={user.id} value={user.id}>
                      {user.fname} {user.lname} ({user.email})
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              {getAvailableUsersForRole(selectedRole).length === 0 && (
                <Alert severity="warning">
                  No available users for the selected role.
                </Alert>
              )}
            </Stack>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
            <Button
              variant="contained"
              onClick={handleAssignUser}
              disabled={!selectedUser}
            >
              Assign
            </Button>
          </DialogActions>
        </Dialog>
      </Container>
    </Layout>
  );
};

export default AssignAnnotators;
