import React, { useState } from 'react';
import {
  Container,
  Paper,
  Typography,
  TextField,
  Button,
  Box,
  Stack,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  FormControlLabel,
  Switch,
  Alert,
  Stepper,
  Step,
  StepLabel,
  StepContent,
} from '@mui/material';
import { Add, Save, ArrowBack } from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import Layout from '../components/Layout';

const CreateProject: React.FC = () => {
  const navigate = useNavigate();
  const [activeStep, setActiveStep] = useState(0);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    data_type: 'text',
    annotation_type: 'sentiment_analysis',
    label_set: ['positive', 'negative', 'neutral'],
    instructions: 'Analyze the sentiment of the given text and classify it as positive, negative, or neutral.',
    quality_control: {
      min_annotators: 2,
      consensus_threshold: 0.8,
      use_gold_standard: true,
      validator_assignment: true,
    },
    examples: [
      { text: 'I love this product!', label: 'positive' },
      { text: 'This is terrible.', label: 'negative' },
      { text: 'It works as expected.', label: 'neutral' }
    ]
  });

  const [customLabel, setCustomLabel] = useState('');
  const [exampleText, setExampleText] = useState('');
  const [exampleLabel, setExampleLabel] = useState('');

  const steps = [
    'Basic Information',
    'Annotation Setup',
    'Quality Control',
    'Examples & Guidelines'
  ];

  const handleChange = (field: string, value: any) => {
    if (field.includes('.')) {
      const [parent, child] = field.split('.');
      setFormData(prev => ({
        ...prev,
        [parent]: {
          ...(prev[parent as keyof typeof prev] as any),
          [child]: value
        }
      }));
    } else {
      setFormData(prev => ({
        ...prev,
        [field]: value
      }));
    }
  };

  const addLabel = () => {
    if (customLabel.trim() && !formData.label_set.includes(customLabel.trim())) {
      setFormData(prev => ({
        ...prev,
        label_set: [...prev.label_set, customLabel.trim()]
      }));
      setCustomLabel('');
    }
  };

  const removeLabel = (label: string) => {
    setFormData(prev => ({
      ...prev,
      label_set: prev.label_set.filter(l => l !== label)
    }));
  };

  const addExample = () => {
    if (exampleText.trim() && exampleLabel.trim()) {
      setFormData(prev => ({
        ...prev,
        examples: [...prev.examples, { text: exampleText.trim(), label: exampleLabel.trim() }]
      }));
      setExampleText('');
      setExampleLabel('');
    }
  };

  const removeExample = (index: number) => {
    setFormData(prev => ({
      ...prev,
      examples: prev.examples.filter((_, i) => i !== index)
    }));
  };

  const handleNext = () => {
    setActiveStep((prevActiveStep) => prevActiveStep + 1);
  };

  const handleBack = () => {
    setActiveStep((prevActiveStep) => prevActiveStep - 1);
  };

  const handleSubmit = async () => {
    try {
      const response = await fetch('http://localhost:8001/api/v1/projects/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({
          ...formData,
          annotation_requirements: [{
            type: formData.annotation_type,
            label_set: formData.label_set,
            instructions: formData.instructions,
            examples: formData.examples
          }]
        })
      });

      if (response.ok) {
        const result = await response.json();
        navigate('/dashboard');
      } else {
        console.error('Failed to create project');
      }
    } catch (error) {
      console.error('Error creating project:', error);
    }
  };

  const getStepContent = (step: number) => {
    switch (step) {
      case 0:
        return (
          <Stack spacing={3}>
            <TextField
              fullWidth
              label="Project Name"
              value={formData.name}
              onChange={(e) => handleChange('name', e.target.value)}
              required
            />
            <TextField
              fullWidth
              label="Description"
              multiline
              rows={4}
              value={formData.description}
              onChange={(e) => handleChange('description', e.target.value)}
              required
            />
            <FormControl fullWidth>
              <InputLabel>Data Type</InputLabel>
              <Select
                value={formData.data_type}
                onChange={(e) => handleChange('data_type', e.target.value)}
              >
                <MenuItem value="text">Text</MenuItem>
                <MenuItem value="image">Image</MenuItem>
                <MenuItem value="audio">Audio</MenuItem>
              </Select>
            </FormControl>
          </Stack>
        );

      case 1:
        return (
          <Stack spacing={3}>
            <FormControl fullWidth>
              <InputLabel>Annotation Type</InputLabel>
              <Select
                value={formData.annotation_type}
                onChange={(e) => handleChange('annotation_type', e.target.value)}
              >
                <MenuItem value="sentiment_analysis">Sentiment Analysis</MenuItem>
                <MenuItem value="classification">Text Classification</MenuItem>
                <MenuItem value="ner">Named Entity Recognition</MenuItem>
                <MenuItem value="qa">Question Answering</MenuItem>
              </Select>
            </FormControl>

            <Box>
              <Typography variant="h6" gutterBottom>Labels</Typography>
              <Stack direction="row" spacing={1} sx={{ mb: 2, flexWrap: 'wrap' }}>
                {formData.label_set.map((label) => (
                  <Chip
                    key={label}
                    label={label}
                    onDelete={() => removeLabel(label)}
                    color="primary"
                    sx={{ mb: 1 }}
                  />
                ))}
              </Stack>
              <Stack direction="row" spacing={1}>
                <TextField
                  size="small"
                  placeholder="Add new label"
                  value={customLabel}
                  onChange={(e) => setCustomLabel(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && addLabel()}
                />
                <Button variant="outlined" onClick={addLabel} startIcon={<Add />}>
                  Add
                </Button>
              </Stack>
            </Box>

            <TextField
              fullWidth
              label="Instructions"
              multiline
              rows={4}
              value={formData.instructions}
              onChange={(e) => handleChange('instructions', e.target.value)}
            />
          </Stack>
        );

      case 2:
        return (
          <Stack spacing={3}>
            <TextField
              fullWidth
              label="Minimum Annotators per Sample"
              type="number"
              value={formData.quality_control.min_annotators}
              onChange={(e) => handleChange('quality_control.min_annotators', parseInt(e.target.value))}
              inputProps={{ min: 1, max: 10 }}
            />
            <TextField
              fullWidth
              label="Consensus Threshold"
              type="number"
              value={formData.quality_control.consensus_threshold}
              onChange={(e) => handleChange('quality_control.consensus_threshold', parseFloat(e.target.value))}
              inputProps={{ min: 0.1, max: 1.0, step: 0.1 }}
              helperText="Agreement threshold for accepting annotations (0.1 - 1.0)"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={formData.quality_control.use_gold_standard}
                  onChange={(e) => handleChange('quality_control.use_gold_standard', e.target.checked)}
                />
              }
              label="Use Gold Standard Samples"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={formData.quality_control.validator_assignment}
                  onChange={(e) => handleChange('quality_control.validator_assignment', e.target.checked)}
                />
              }
              label="Require Validator Review"
            />
          </Stack>
        );

      case 3:
        return (
          <Stack spacing={3}>
            <Box>
              <Typography variant="h6" gutterBottom>Examples</Typography>
              {formData.examples.map((example, index) => (
                <Paper key={index} sx={{ p: 2, mb: 1 }}>
                  <Stack direction="row" justifyContent="space-between" alignItems="center">
                    <Box>
                      <Typography variant="body2" gutterBottom>"{example.text}"</Typography>
                      <Chip label={example.label} size="small" color="primary" />
                    </Box>
                    <Button size="small" color="error" onClick={() => removeExample(index)}>
                      Remove
                    </Button>
                  </Stack>
                </Paper>
              ))}
              
              <Paper sx={{ p: 2, mt: 2 }}>
                <Typography variant="subtitle2" gutterBottom>Add New Example</Typography>
                <Stack spacing={2}>
                  <TextField
                    fullWidth
                    size="small"
                    placeholder="Example text"
                    value={exampleText}
                    onChange={(e) => setExampleText(e.target.value)}
                  />
                  <FormControl fullWidth size="small">
                    <InputLabel>Label</InputLabel>
                    <Select
                      value={exampleLabel}
                      onChange={(e) => setExampleLabel(e.target.value)}
                    >
                      {formData.label_set.map(label => (
                        <MenuItem key={label} value={label}>{label}</MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                  <Button variant="outlined" onClick={addExample} startIcon={<Add />}>
                    Add Example
                  </Button>
                </Stack>
              </Paper>
            </Box>
          </Stack>
        );

      default:
        return 'Unknown step';
    }
  };

  return (
    <Layout>
      <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
        <Paper sx={{ p: 4 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 4 }}>
            <Button
              startIcon={<ArrowBack />}
              onClick={() => navigate('/dashboard')}
              sx={{ mr: 2 }}
            >
              Back
            </Button>
            <Typography variant="h4">Create New Project</Typography>
          </Box>

          <Stepper activeStep={activeStep} orientation="vertical">
            {steps.map((label, index) => (
              <Step key={label}>
                <StepLabel>{label}</StepLabel>
                <StepContent>
                  {getStepContent(index)}
                  <Box sx={{ mb: 2, mt: 3 }}>
                    <div>
                      {index === steps.length - 1 ? (
                        <Button
                          variant="contained"
                          onClick={handleSubmit}
                          sx={{ mt: 1, mr: 1 }}
                          startIcon={<Save />}
                        >
                          Create Project
                        </Button>
                      ) : (
                        <Button
                          variant="contained"
                          onClick={handleNext}
                          sx={{ mt: 1, mr: 1 }}
                        >
                          Continue
                        </Button>
                      )}
                      <Button
                        disabled={index === 0}
                        onClick={handleBack}
                        sx={{ mt: 1, mr: 1 }}
                      >
                        Back
                      </Button>
                    </div>
                  </Box>
                </StepContent>
              </Step>
            ))}
          </Stepper>

          {activeStep === steps.length && (
            <Paper square elevation={0} sx={{ p: 3 }}>
              <Typography>All steps completed - project ready to create!</Typography>
            </Paper>
          )}
        </Paper>
      </Container>
    </Layout>
  );
};

export default CreateProject;
