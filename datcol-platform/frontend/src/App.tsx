import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { AuthProvider, useAuth } from './context/AuthContext';
import Layout from './components/Layout';
import DashboardRouter from './pages/dashboard/DashboardRouter';
import Landing from './pages/Landing';
import Login from './pages/Login';
import Register from './pages/Register';
import TextAnnotation from './pages/TextAnnotation';
import CreateProject from './pages/CreateProject';
import AssignAnnotators from './pages/AssignAnnotators';
import CircularProgress from '@mui/material/CircularProgress';
import Box from '@mui/material/Box';

// Create Material-UI theme
const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
  },
});

// Protected Route Component
const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          height: '100vh',
        }}
      >
        <CircularProgress />
      </Box>
    );
  }

  return isAuthenticated ? <>{children}</> : <Navigate to="/login" />;
};

// Public Route Component (redirects to dashboard if authenticated)
const PublicRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          height: '100vh',
        }}
      >
        <CircularProgress />
      </Box>
    );
  }

  return isAuthenticated ? <Navigate to="/dashboard" /> : <>{children}</>;
};

function AppContent() {
  return (
    <Routes>
      {/* Public Routes */}
      <Route 
        path="/" 
        element={<Navigate to="/login" replace />}
      />
      <Route 
        path="/login" 
        element={
          <PublicRoute>
            <Login />
          </PublicRoute>
        } 
      />
      <Route 
        path="/register" 
        element={
          <PublicRoute>
            <Register />
          </PublicRoute>
        } 
      />
      <Route 
        path="/landing" 
        element={
          <PublicRoute>
            <Landing />
          </PublicRoute>
        } 
      />

      {/* Protected Routes */}
      <Route 
        path="/dashboard" 
        element={
          <ProtectedRoute>
            <DashboardRouter />
          </ProtectedRoute>
        } 
      />

      <Route 
        path="/projects/create" 
        element={
          <ProtectedRoute>
            <CreateProject />
          </ProtectedRoute>
        } 
      />

      <Route 
        path="/projects/:projectId/assign" 
        element={
          <ProtectedRoute>
            <AssignAnnotators />
          </ProtectedRoute>
        } 
      />

      {/* Placeholder routes for other pages */}
      <Route 
        path="/projects" 
        element={
          <ProtectedRoute>
            <Layout>
              <div>Projects Page - Coming Soon</div>
            </Layout>
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/annotate/text/:projectId?" 
        element={
          <ProtectedRoute>
            <TextAnnotation />
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/tasks" 
        element={
          <ProtectedRoute>
            <Layout>
              <div>Tasks Page - Coming Soon</div>
            </Layout>
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/llm" 
        element={
          <ProtectedRoute>
            <Layout>
              <div>LLM Hub - Coming Soon</div>
            </Layout>
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/users" 
        element={
          <ProtectedRoute>
            <Layout>
              <div>Users Management - Coming Soon</div>
            </Layout>
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/profile" 
        element={
          <ProtectedRoute>
            <Layout>
              <div>User Profile - Coming Soon</div>
            </Layout>
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/settings" 
        element={
          <ProtectedRoute>
            <Layout>
              <div>Settings - Coming Soon</div>
            </Layout>
          </ProtectedRoute>
        } 
      />

      {/* Catch all route */}
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
}

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AuthProvider>
        <Router>
          <AppContent />
        </Router>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;
