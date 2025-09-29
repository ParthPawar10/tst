import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import AdminDashboard from './AdminDashboard';
import AnnotatorDashboard from './AnnotatorDashboard';
import ValidatorDashboard from './ValidatorDashboard';
import { CircularProgress, Box } from '@mui/material';

const DashboardRouter: React.FC = () => {
  const { user, isLoading } = useAuth();

  // Show loading spinner while authentication is in progress
  if (isLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="100vh">
        <CircularProgress />
      </Box>
    );
  }

  // Only redirect to login if we're not loading AND there's no user
  if (!isLoading && !user) {
    return <Navigate to="/login" replace />;
  }

  // If we have a user, route based on user role (support multiple roles)
  if (user?.role?.includes('admin' as any)) {
    return <AdminDashboard />;
  }
  
  if (user?.role?.includes('validator' as any)) {
    return <ValidatorDashboard />;
  }
  
  if (user?.role?.includes('annotator' as any)) {
    return <AnnotatorDashboard />;
  }

  // Default fallback - redirect to login if no valid role (but only if not loading)
  if (!isLoading) {
    return <Navigate to="/login" replace />;
  }

  // Fallback loading state
  return (
    <Box display="flex" justifyContent="center" alignItems="center" minHeight="100vh">
      <CircularProgress />
    </Box>
  );
};

export default DashboardRouter;
