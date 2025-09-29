import React, { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Typography,
  Card,
  CardContent,
  Button,
  Stack,
  Chip,
  Alert,
  Paper,
  LinearProgress,
  IconButton,
} from '@mui/material';
import {
  ThumbUp,
  ThumbDown,
  Help,
  SkipNext,
  CheckCircle,
  ArrowForward,
  ArrowBack,
} from '@mui/icons-material';
import { useParams, useNavigate } from 'react-router-dom';
import Layout from '../components/Layout';
import { useAuth } from '../context/AuthContext';
import { UserRole } from '../types';

interface TextSample {
  _id: string;
  sample_id: string;
  content: {
    text: string;
    source: string;
  };
  metadata: any;
  annotation_count: number;
  gold_standard: boolean;
  difficulty_level: number;
}

interface Project {
  _id: string;
  name: string;
  description: string;
  annotation_requirements: Array<{
    type: string;
    label_set: string[];
    instructions: string;
    examples: Array<{ text: string; label: string }>;
  }>;
}

const TextAnnotation: React.FC = () => {
  const { user } = useAuth();
  const { projectId } = useParams();
  const navigate = useNavigate();
  const [project, setProject] = useState<Project | null>(null);
  const [currentSample, setCurrentSample] = useState<TextSample | null>(null);
  const [samples, setSamples] = useState<TextSample[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedLabel, setSelectedLabel] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [showInstructions, setShowInstructions] = useState(false);
  
  // Check user role
  const isAnnotator = user?.role?.includes(UserRole.ANNOTATOR) ?? false;
  const isValidator = user?.role?.includes(UserRole.VALIDATOR) ?? false;
  const userRole = isAnnotator ? 'annotator' : isValidator ? 'validator' : 'unknown';

  // Use the project ID from URL or fallback to our test project
  const currentProjectId = projectId || '68b6d7faa64e96e35adb6647';

  useEffect(() => {
    loadProject();
    loadSamples();
  }, []);

  useEffect(() => {
    if (samples.length > 0 && currentIndex < samples.length) {
      setCurrentSample(samples[currentIndex]);
      setSelectedLabel(null);
    }
  }, [samples, currentIndex]);

  const loadProject = async () => {
    try {
      const response = await fetch(`http://localhost:8001/api/v1/projects/${currentProjectId}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        setProject(data.project);
      }
    } catch (error) {
      console.error('Error loading project:', error);
    }
  };

  const loadSamples = async () => {
    try {
      // For now, we'll simulate loading samples since the API endpoint might need adjustment
      const mockSamples: TextSample[] = [
        {
          _id: '1',
          sample_id: 'text_001',
          content: {
            text: "I absolutely love this new smartphone! The camera quality is amazing and the battery lasts all day.",
            source: "product_review"
          },
          metadata: { product: "smartphone", rating: 5 },
          annotation_count: 0,
          gold_standard: false,
          difficulty_level: 2
        },
        {
          _id: '2',
          sample_id: 'text_002',
          content: {
            text: "The service at this restaurant was really disappointing. The food took forever to arrive and was cold.",
            source: "restaurant_review"
          },
          metadata: { restaurant: "italian_place", rating: 2 },
          annotation_count: 0,
          gold_standard: false,
          difficulty_level: 3
        },
        {
          _id: '3',
          sample_id: 'text_003',
          content: {
            text: "The product is decent. It works as expected but nothing special about it. Fair for the price.",
            source: "product_review"
          },
          metadata: { product: "headphones", rating: 3 },
          annotation_count: 0,
          gold_standard: true,
          difficulty_level: 4
        },
        {
          _id: '4',
          sample_id: 'text_004',
          content: {
            text: "Excellent customer support! They resolved my issue quickly and were very professional.",
            source: "support_feedback"
          },
          metadata: { support_channel: "live_chat" },
          annotation_count: 0,
          gold_standard: false,
          difficulty_level: 1
        },
        {
          _id: '5',
          sample_id: 'text_005',
          content: {
            text: "I'm not sure how I feel about this update. Some features are better but others seem worse.",
            source: "software_feedback"
          },
          metadata: { software: "mobile_app" },
          annotation_count: 0,
          gold_standard: false,
          difficulty_level: 5
        }
      ];

      setSamples(mockSamples);
      setLoading(false);
    } catch (error) {
      console.error('Error loading samples:', error);
      setLoading(false);
    }
  };

  const submitAnnotation = async () => {
    if (!selectedLabel || !currentSample) return;

    setSubmitting(true);
    try {
      // TODO: Implement actual API call to submit annotation
      console.log('Submitting annotation:', {
        sample_id: currentSample.sample_id,
        label: selectedLabel,
        user_id: user?.id,
        role: userRole
      });

      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));

      // Move to next sample
      if (currentIndex < samples.length - 1) {
        setCurrentIndex(currentIndex + 1);
      }
    } catch (error) {
      console.error('Error submitting annotation:', error);
    } finally {
      setSubmitting(false);
    }
  };

  const skipSample = () => {
    if (currentIndex < samples.length - 1) {
      setCurrentIndex(currentIndex + 1);
    }
  };

  const goToPrevious = () => {
    if (currentIndex > 0) {
      setCurrentIndex(currentIndex - 1);
    }
  };

  if (loading) {
    return (
      <Layout>
        <Container maxWidth="md" sx={{ mt: 4 }}>
          <LinearProgress />
          <Typography sx={{ mt: 2 }}>Loading annotation task...</Typography>
        </Container>
      </Layout>
    );
  }

  if (!currentSample) {
    return (
      <Layout>
        <Container maxWidth="md" sx={{ mt: 4 }}>
          <Alert severity="info">No more samples to annotate!</Alert>
        </Container>
      </Layout>
    );
  }

  const requirement = project?.annotation_requirements[0];
  const progress = ((currentIndex + 1) / samples.length) * 100;

  return (
    <Layout>
      <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
        {/* Header */}
        <Box sx={{ mb: 4 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="h4" gutterBottom>
              Text Sentiment Analysis - {userRole === 'annotator' ? 'Annotation' : 'Validation'}
            </Typography>
            <Button
              variant="outlined"
              onClick={() => navigate('/dashboard')}
            >
              Back to Dashboard
            </Button>
          </Box>
          <Typography variant="body1" color="text.secondary">
            {userRole === 'annotator' 
              ? 'Analyze the sentiment of the given text and select the appropriate label.' 
              : 'Review and validate the annotations made by annotators.'}
          </Typography>
          
          {/* Progress */}
          <Box sx={{ mt: 2 }}>
            <Stack direction="row" alignItems="center" spacing={2}>
              <Typography variant="body2">
                Sample {currentIndex + 1} of {samples.length}
              </Typography>
              <LinearProgress 
                variant="determinate" 
                value={progress} 
                sx={{ flexGrow: 1 }}
              />
              <Typography variant="body2">{Math.round(progress)}%</Typography>
            </Stack>
          </Box>
        </Box>

        {/* Sample Information */}
        <Stack direction="row" spacing={1} sx={{ mb: 2 }}>
          <Chip 
            label={`ID: ${currentSample.sample_id}`} 
            size="small" 
          />
          <Chip 
            label={`Source: ${currentSample.content.source}`} 
            size="small" 
            color="primary"
          />
          {currentSample.gold_standard && (
            <Chip 
              label="Gold Standard" 
              size="small" 
              color="warning"
            />
          )}
          <Chip 
            label={`Difficulty: ${currentSample.difficulty_level}/5`} 
            size="small" 
          />
        </Stack>

        {/* Text to Annotate */}
        <Paper sx={{ p: 3, mb: 3, bgcolor: 'grey.50' }}>
          <Typography variant="h6" gutterBottom>
            Text to Analyze:
          </Typography>
          <Typography 
            variant="body1" 
            sx={{ 
              fontSize: '1.1rem', 
              lineHeight: 1.6,
              fontStyle: 'italic',
              color: 'text.primary'
            }}
          >
            "{currentSample.content.text}"
          </Typography>
        </Paper>

        {/* Annotation Interface */}
        <Card sx={{ mb: 3 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Select Sentiment:
            </Typography>
            
            <Stack direction="row" spacing={2} sx={{ mb: 3 }}>
              {requirement?.label_set.map((label) => (
                <Button
                  key={label}
                  variant={selectedLabel === label ? "contained" : "outlined"}
                  onClick={() => setSelectedLabel(label)}
                  startIcon={
                    label === 'positive' ? <ThumbUp /> :
                    label === 'negative' ? <ThumbDown /> :
                    <Help />
                  }
                  color={
                    label === 'positive' ? 'success' :
                    label === 'negative' ? 'error' :
                    'primary'
                  }
                  size="large"
                  sx={{ minWidth: 120 }}
                >
                  {label.charAt(0).toUpperCase() + label.slice(1)}
                </Button>
              ))}
            </Stack>

            {/* Examples */}
            {requirement?.examples && (
              <Box sx={{ mb: 3 }}>
                <Typography variant="subtitle2" gutterBottom>
                  Examples:
                </Typography>
                {requirement.examples.map((example, index) => (
                  <Box key={index} sx={{ mb: 1, p: 2, bgcolor: 'grey.100', borderRadius: 1 }}>
                    <Typography variant="body2" gutterBottom>
                      "{example.text}"
                    </Typography>
                    <Chip 
                      label={example.label} 
                      size="small"
                      color={
                        example.label === 'positive' ? 'success' :
                        example.label === 'negative' ? 'error' :
                        'primary'
                      }
                    />
                  </Box>
                ))}
              </Box>
            )}
          </CardContent>
        </Card>

        {/* Action Buttons */}
        <Stack direction="row" spacing={2} justifyContent="space-between">
          <Button
            startIcon={<ArrowBack />}
            onClick={goToPrevious}
            disabled={currentIndex === 0}
          >
            Previous
          </Button>

          <Stack direction="row" spacing={2}>
            <Button
              variant="outlined"
              startIcon={<SkipNext />}
              onClick={skipSample}
              disabled={submitting}
            >
              Skip
            </Button>
            
            <Button
              variant="contained"
              startIcon={submitting ? undefined : <CheckCircle />}
              onClick={submitAnnotation}
              disabled={!selectedLabel || submitting}
              size="large"
            >
              {submitting ? 'Submitting...' : 'Submit Annotation'}
            </Button>
          </Stack>

          <Button
            endIcon={<ArrowForward />}
            onClick={() => setCurrentIndex(currentIndex + 1)}
            disabled={currentIndex >= samples.length - 1}
          >
            Next
          </Button>
        </Stack>
      </Container>
    </Layout>
  );
};

export default TextAnnotation;
