import React, { useState } from 'react';
import { Link as RouterLink, useNavigate } from 'react-router-dom';
import {
  Box,
  Container,
  Paper,
  Typography,
  TextField,
  Button,
  Link,
  Alert,
  Stack,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Divider,
} from '@mui/material';
import { PersonAdd, Email, Lock, Person } from '@mui/icons-material';
import { useAuth } from '../context/AuthContext';

interface RegisterForm {
  fname: string;
  lname: string;
  username: string;
  email: string;
  password: string;
  confirmPassword: string;
  role: string;
  bio?: string;
}

const Register: React.FC = () => {
  const navigate = useNavigate();
  const { register } = useAuth();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [form, setForm] = useState<RegisterForm>({
    fname: '',
    lname: '',
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
    role: 'annotator',
    bio: '',
  });

  const handleChange = (e: any) => {
    const { name, value } = e.target;
    setForm(prev => ({
      ...prev,
      [name as string]: value,
    }));
  };

  const validateForm = (): string | null => {
    if (!form.fname.trim()) return 'First name is required';
    if (!form.lname.trim()) return 'Last name is required';
    if (!form.username.trim()) return 'Username is required';
    if (!form.email.trim()) return 'Email is required';
    if (!form.email.includes('@')) return 'Please enter a valid email';
    if (form.password.length < 8) return 'Password must be at least 8 characters';
    if (form.password !== form.confirmPassword) return 'Passwords do not match';
    if (!form.role) return 'Please select a role';
    return null;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    const validationError = validateForm();
    if (validationError) {
      setError(validationError);
      return;
    }

    setLoading(true);
    try {
      await register({
        fname: form.fname,
        lname: form.lname,
        username: form.username,
        email: form.email,
        password: form.password,
        role: form.role as any,
        bio: form.bio,
      });
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Registration failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const roleDescriptions = {
    annotator: 'Perfect for data labeling and annotation tasks',
    admin: 'Full platform access and user management',
    client: 'Project oversight and result review',
    researcher: 'Access to analytics and research tools',
  };

  return (
    <Container component="main" maxWidth="md">
      <Box
        sx={{
          minHeight: '100vh',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
          py: 4,
        }}
      >
        <Paper
          elevation={3}
          sx={{
            p: 4,
            borderRadius: 2,
            backgroundColor: 'background.paper',
          }}
        >
          <Box sx={{ textAlign: 'center', mb: 4 }}>
            <PersonAdd sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
            <Typography component="h1" variant="h4" gutterBottom>
              Create Your Account
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Join the DatCol Platform and start your data annotation journey
            </Typography>
          </Box>

          {error && (
            <Alert severity="error" sx={{ mb: 3 }}>
              {error}
            </Alert>
          )}

          <Box component="form" onSubmit={handleSubmit}>
            <Stack spacing={3}>
              {/* Personal Information */}
              <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Person /> Personal Information
              </Typography>
              
              <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
                <TextField
                  required
                  fullWidth
                  name="fname"
                  label="First Name"
                  value={form.fname}
                  onChange={handleChange}
                  disabled={loading}
                />
                <TextField
                  required
                  fullWidth
                  name="lname"
                  label="Last Name"
                  value={form.lname}
                  onChange={handleChange}
                  disabled={loading}
                />
              </Stack>

              <TextField
                required
                fullWidth
                name="username"
                label="Username"
                value={form.username}
                onChange={handleChange}
                disabled={loading}
                autoComplete="username"
                helperText="Choose a unique username"
              />

              <Divider />

              {/* Account Information */}
              <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Email /> Account Information
              </Typography>

              <TextField
                required
                fullWidth
                name="email"
                label="Email Address"
                type="email"
                value={form.email}
                onChange={handleChange}
                disabled={loading}
                autoComplete="email"
              />

              <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
                <TextField
                  required
                  fullWidth
                  name="password"
                  label="Password"
                  type="password"
                  value={form.password}
                  onChange={handleChange}
                  disabled={loading}
                  autoComplete="new-password"
                  helperText="Minimum 8 characters"
                />
                <TextField
                  required
                  fullWidth
                  name="confirmPassword"
                  label="Confirm Password"
                  type="password"
                  value={form.confirmPassword}
                  onChange={handleChange}
                  disabled={loading}
                  autoComplete="new-password"
                />
              </Stack>

              <Divider />

              {/* Role Selection */}
              <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Lock /> Role Selection
              </Typography>

              <FormControl fullWidth required>
                <InputLabel>Role</InputLabel>
                <Select
                  name="role"
                  value={form.role}
                  label="Role"
                  onChange={handleChange}
                  disabled={loading}
                >
                  <MenuItem value="annotator">
                    <Box>
                      <Typography variant="body1">Annotator</Typography>
                      <Typography variant="caption" color="text.secondary">
                        {roleDescriptions.annotator}
                      </Typography>
                    </Box>
                  </MenuItem>
                  <MenuItem value="researcher">
                    <Box>
                      <Typography variant="body1">Researcher</Typography>
                      <Typography variant="caption" color="text.secondary">
                        {roleDescriptions.researcher}
                      </Typography>
                    </Box>
                  </MenuItem>
                  <MenuItem value="client">
                    <Box>
                      <Typography variant="body1">Client</Typography>
                      <Typography variant="caption" color="text.secondary">
                        {roleDescriptions.client}
                      </Typography>
                    </Box>
                  </MenuItem>
                  <MenuItem value="admin">
                    <Box>
                      <Typography variant="body1">Admin</Typography>
                      <Typography variant="caption" color="text.secondary">
                        {roleDescriptions.admin}
                      </Typography>
                    </Box>
                  </MenuItem>
                </Select>
              </FormControl>

              <TextField
                fullWidth
                name="bio"
                label="Bio (Optional)"
                value={form.bio}
                onChange={handleChange}
                disabled={loading}
                placeholder="Tell us about yourself"
                multiline
                rows={3}
              />

              <Button
                type="submit"
                fullWidth
                variant="contained"
                disabled={loading}
                sx={{ py: 1.5, mt: 3 }}
              >
                {loading ? 'Creating Account...' : 'Create Account'}
              </Button>

              <Box sx={{ textAlign: 'center', mt: 2 }}>
                <Typography variant="body2">
                  Already have an account?{' '}
                  <Link component={RouterLink} to="/login" underline="hover">
                    Sign in here
                  </Link>
                </Typography>
              </Box>
            </Stack>
          </Box>
        </Paper>
      </Box>
    </Container>
  );
};

export default Register;
