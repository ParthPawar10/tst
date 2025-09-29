import React from 'react';
import {
  Box,
  Container,
  Typography,
  Button,
  Paper,
  Stack,
  Card,
  CardContent,
} from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';
import {
  DataUsage,
  Speed,
  Security,
  CloudUpload,
  Analytics,
  Group,
} from '@mui/icons-material';

const Landing: React.FC = () => {
  const features = [
    {
      icon: <DataUsage fontSize="large" />,
      title: 'Smart Data Collection',
      description: 'Automated data gathering from multiple sources with intelligent filtering and preprocessing.',
    },
    {
      icon: <Speed fontSize="large" />,
      title: 'High Performance',
      description: 'Lightning-fast processing capabilities with scalable architecture for enterprise needs.',
    },
    {
      icon: <Security fontSize="large" />,
      title: 'Secure & Compliant',
      description: 'Enterprise-grade security with GDPR compliance and data encryption.',
    },
    {
      icon: <CloudUpload fontSize="large" />,
      title: 'Cloud Integration',
      description: 'Seamless integration with major cloud platforms and storage solutions.',
    },
    {
      icon: <Analytics fontSize="large" />,
      title: 'Advanced Analytics',
      description: 'Comprehensive data analysis with machine learning capabilities.',
    },
    {
      icon: <Group fontSize="large" />,
      title: 'Team Collaboration',
      description: 'Built-in collaboration tools for teams with role-based access control.',
    },
  ];

  const FeatureCard = ({ feature }: { feature: any }) => (
    <Card sx={{ height: '100%', transition: 'transform 0.2s', '&:hover': { transform: 'translateY(-4px)' } }}>
      <CardContent sx={{ textAlign: 'center', p: 3 }}>
        <Box sx={{ color: 'primary.main', mb: 2 }}>
          {feature.icon}
        </Box>
        <Typography variant="h6" gutterBottom>
          {feature.title}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          {feature.description}
        </Typography>
      </CardContent>
    </Card>
  );

  return (
    <Box>
      {/* Hero Section */}
      <Box
        sx={{
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          color: 'white',
          py: 10,
          mb: 8,
        }}
      >
        <Container maxWidth="lg">
          <Box sx={{ textAlign: 'center' }}>
            <Typography
              variant="h2"
              component="h1"
              gutterBottom
              sx={{
                fontWeight: 'bold',
                fontSize: { xs: '2.5rem', md: '3.5rem' },
              }}
            >
              DatCol Platform
            </Typography>
            <Typography
              variant="h5"
              component="p"
              sx={{ mb: 4, maxWidth: '600px', mx: 'auto', opacity: 0.9 }}
            >
              The next-generation data collection and annotation platform
              for machine learning and AI projects
            </Typography>
            <Stack
              direction={{ xs: 'column', sm: 'row' }}
              spacing={2}
              justifyContent="center"
              sx={{ mt: 4 }}
            >
              <Button
                component={RouterLink}
                to="/register"
                variant="contained"
                size="large"
                sx={{
                  bgcolor: 'rgba(255, 255, 255, 0.2)',
                  backdropFilter: 'blur(10px)',
                  '&:hover': {
                    bgcolor: 'rgba(255, 255, 255, 0.3)',
                  },
                  px: 4,
                  py: 1.5,
                }}
              >
                Get Started Free
              </Button>
              <Button
                component={RouterLink}
                to="/login"
                variant="outlined"
                size="large"
                sx={{
                  borderColor: 'rgba(255, 255, 255, 0.5)',
                  color: 'white',
                  '&:hover': {
                    borderColor: 'white',
                    bgcolor: 'rgba(255, 255, 255, 0.1)',
                  },
                  px: 4,
                  py: 1.5,
                }}
              >
                Sign In
              </Button>
            </Stack>
          </Box>
        </Container>
      </Box>

      {/* Stats Section */}
      <Container maxWidth="lg" sx={{ mb: 8 }}>
        <Paper
          elevation={3}
          sx={{
            p: 4,
            borderRadius: 2,
            background: 'linear-gradient(45deg, #f8f9fa 0%, #e9ecef 100%)',
          }}
        >
          <Stack
            direction={{ xs: 'column', md: 'row' }}
            spacing={4}
            justifyContent="space-around"
            textAlign="center"
          >
            <Box>
              <Typography variant="h3" color="primary" sx={{ fontWeight: 'bold' }}>
                10K+
              </Typography>
              <Typography variant="h6" color="text.secondary">
                Active Users
              </Typography>
            </Box>
            <Box>
              <Typography variant="h3" color="primary" sx={{ fontWeight: 'bold' }}>
                1M+
              </Typography>
              <Typography variant="h6" color="text.secondary">
                Data Points Processed
              </Typography>
            </Box>
            <Box>
              <Typography variant="h3" color="primary" sx={{ fontWeight: 'bold' }}>
                500+
              </Typography>
              <Typography variant="h6" color="text.secondary">
                Projects Completed
              </Typography>
            </Box>
            <Box>
              <Typography variant="h3" color="primary" sx={{ fontWeight: 'bold' }}>
                99.9%
              </Typography>
              <Typography variant="h6" color="text.secondary">
                Uptime
              </Typography>
            </Box>
          </Stack>
        </Paper>
      </Container>

      {/* Features Section */}
      <Container maxWidth="lg" sx={{ mb: 8 }}>
        <Box sx={{ textAlign: 'center', mb: 6 }}>
          <Typography variant="h3" component="h2" gutterBottom>
            Powerful Features
          </Typography>
          <Typography variant="h6" color="text.secondary" sx={{ maxWidth: '600px', mx: 'auto' }}>
            Everything you need to collect, process, and annotate data
            for your machine learning projects
          </Typography>
        </Box>

        <Stack
          direction="row"
          flexWrap="wrap"
          spacing={3}
          justifyContent="center"
        >
          {features.map((feature, index) => (
            <Box key={index} sx={{ width: { xs: '100%', sm: '45%', md: '30%' } }}>
              <FeatureCard feature={feature} />
            </Box>
          ))}
        </Stack>
      </Container>

      {/* CTA Section */}
      <Box
        sx={{
          bgcolor: 'primary.main',
          color: 'white',
          py: 8,
          textAlign: 'center',
        }}
      >
        <Container maxWidth="md">
          <Typography variant="h4" component="h2" gutterBottom>
            Ready to Get Started?
          </Typography>
          <Typography variant="h6" sx={{ mb: 4, opacity: 0.9 }}>
            Join thousands of researchers and data scientists who trust
            DatCol Platform for their data collection needs.
          </Typography>
          <Button
            component={RouterLink}
            to="/register"
            variant="contained"
            size="large"
            sx={{
              bgcolor: 'white',
              color: 'primary.main',
              '&:hover': {
                bgcolor: 'rgba(255, 255, 255, 0.9)',
              },
              px: 4,
              py: 1.5,
            }}
          >
            Start Your Free Trial
          </Button>
        </Container>
      </Box>
    </Box>
  );
};

export default Landing;
