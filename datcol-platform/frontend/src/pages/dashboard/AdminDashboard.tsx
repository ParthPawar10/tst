import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Paper,
  Card,
  CardContent,
  CardHeader,
  Button,
  Tabs,
  Tab,
  Alert,
  CircularProgress,
  Stack,
  ListItemText,
  Divider,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  FormControlLabel,
  Checkbox,
  LinearProgress
} from '@mui/material';
import {
  Dashboard,
  Assignment,
  Group,
  Layers,
  Add,
  Analytics,
  AssignmentInd,
  Edit,
  Delete,
  Visibility,
  AutoAwesome,
  Refresh,
  FileDownload
} from '@mui/icons-material';
import DashboardLayout from '../shared/layouts/DashboardLayout';
import { useAuth } from '../../context/AuthContext';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`admin-tabpanel-${index}`}
      aria-labelledby={`admin-tab-${index}`}
      {...other}
    >
      {value === index && (
        <Box sx={{ p: 3 }}>
          {children}
        </Box>
      )}
    </div>
  );
}

function a11yProps(index: number) {
  return {
    id: `admin-tab-${index}`,
    'aria-controls': `admin-tabpanel-${index}`,
  };
}

const AdminDashboard: React.FC = () => {
  const { user } = useAuth();
  
  // API Configuration
  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001/api/v1';
  
  // Test backend connectivity
  const testBackendConnection = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/health`, { 
        method: 'GET',
        signal: AbortSignal.timeout(5000) // 5 second timeout
      });
      return response.ok;
    } catch (error) {
      console.error('Backend connection test failed:', error);
      return false;
    }
  };
  
  const [tabValue, setTabValue] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [dashboardStats, setDashboardStats] = useState<any>(null);
  
  // Data management state
  const [projects, setProjects] = useState<any[]>([]);
  const [tasks, setTasks] = useState<any[]>([]);
  const [batches, setBatches] = useState<any[]>([]);
  // const [assignments, setAssignments] = useState<any[]>([]);
  const [availableUsers, setAvailableUsers] = useState<any[]>([]);
  const [assignmentStats, setAssignmentStats] = useState<any>({
    users_with_workload: [],
    recommendations: [],
    total_active_assignments: 0,
    available_users_count: 0
  });
  const [analyticsData, setAnalyticsData] = useState<any>(null);
  
  // Dialog states
  const [taskDialog, setTaskDialog] = useState(false);
  const [batchDialog, setBatchDialog] = useState(false);
  const [assignDialog, setAssignDialog] = useState(false);
  const [projectDialog, setProjectDialog] = useState(false);
  const [createUserDialog, setCreateUserDialog] = useState(false);
  const [editProjectDialog, setEditProjectDialog] = useState(false);
  const [deleteProjectDialog, setDeleteProjectDialog] = useState(false);
  const [selectedProject, setSelectedProject] = useState<any>(null);
  const [deleteConfirmation, setDeleteConfirmation] = useState({ projectName: '', adminPassword: '' });
  const [taskDetailsDialog, setTaskDetailsDialog] = useState(false);
  const [selectedTask, setSelectedTask] = useState<any>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [availableTaskTypes, setAvailableTaskTypes] = useState<any[]>([]);
  
  // Form states
  const [newTask, setNewTask] = useState({
    title: '',
    description: '',
    task_type: 'text_translation',
    task_types: [] as string[],
    project_id: '',
    priority: 'medium',
    sample_id: '',
    data_type: 'text',
    content: '',
    file_path: '',
    gold_standard: false,
    required_annotations: ['classification'],
    requires_validation: true,
    files: [] as File[]
  });

  const [newProject, setNewProject] = useState({
    title: '',
    description: '',
    data_types: ['text'],
    guidelines: '',
    requirements: '',
    quality_threshold: 0.8,
    deadline: '',
    languages: ['en'],
    status: 'active'
  });

  const [newBatch, setNewBatch] = useState({
    name: '',
    description: '',
    project_id: '',
    data_type: 'text',
    task_types: [] as string[],
    num_tasks: 10,
    files: [] as File[]
  });

  const [newUser, setNewUser] = useState({
    username: '',
    email: '',
    password: '',
    fname: '',
    lname: '',
    role: ['annotator'],
    skills: [],
    languages: ['en']
  });

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      
      // Load real dashboard statistics
      const statsResponse = await fetch(`${API_BASE_URL}/admin/dashboard/stats`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (statsResponse.ok) {
        const stats = await statsResponse.json();
        setDashboardStats(stats);
      }
      
      // Load real users
      const usersResponse = await fetch(`${API_BASE_URL}/admin/users`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (usersResponse.ok) {
        const usersData = await usersResponse.json();
        console.log('Loaded users:', usersData.users);
        setAvailableUsers(usersData.users || []);
      } else {
        console.error('Failed to load users:', usersResponse.status, usersResponse.statusText);
      }
      
      // Load real projects
      const projectsResponse = await fetch(`${API_BASE_URL}/admin/projects`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (projectsResponse.ok) {
        const projectsData = await projectsResponse.json();
        setProjects(projectsData.projects || []);
      }
      
      // Load real tasks
      const tasksResponse = await fetch(`${API_BASE_URL}/admin/tasks`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (tasksResponse.ok) {
        const tasksData = await tasksResponse.json();
        setTasks(tasksData.tasks || []);
      }
      
      // Load real batches
      const batchesResponse = await fetch(`${API_BASE_URL}/admin/batches`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (batchesResponse.ok) {
        const batchesData = await batchesResponse.json();
        setBatches(batchesData.batches || []);
      }

      // Load assignment dashboard data
      const assignmentResponse = await fetch(`${API_BASE_URL}/admin/assignment-dashboard`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (assignmentResponse.ok) {
        const assignmentData = await assignmentResponse.json();
        setAssignmentStats(assignmentData);
      }

      // Load analytics data
      const analyticsResponse = await fetch(`${API_BASE_URL}/admin/analytics`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (analyticsResponse.ok) {
        const analyticsData = await analyticsResponse.json();
        setAnalyticsData(analyticsData);
      }
    
    } catch (error) {
      console.error('Error loading dashboard data:', error);
      setError('Failed to load dashboard data');
      // Keep existing data on error instead of clearing
      
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    // Check if user has admin role
    if (!user?.role?.includes('admin' as any)) {
      setError('Admin access required');
      return;
    }

    loadDashboardData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]); // Only depend on user, not loadDashboardData to avoid infinite loops

  const refreshAssignmentData = async () => {
    try {
      const token = localStorage.getItem('token');
      if (!token) return;

      // Reload assignment dashboard data
      const assignmentResponse = await fetch(`${API_BASE_URL}/admin/assignment-dashboard`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (assignmentResponse.ok) {
        const assignmentData = await assignmentResponse.json();
        setAssignmentStats(assignmentData);
      }

      // Reload users to get updated data
      const usersResponse = await fetch(`${API_BASE_URL}/admin/users`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (usersResponse.ok) {
        const usersData = await usersResponse.json();
        setAvailableUsers(usersData.users || []);
      }
    } catch (error) {
      console.error('Error refreshing assignment data:', error);
    }
  };

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  // Create User Handler
  const handleCreateUser = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      
      const response = await fetch(`${API_BASE_URL}/admin/users`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(newUser)
      });

      if (response.ok) {
        setCreateUserDialog(false);
        setNewUser({
          username: '',
          fname: '',
          lname: '',
          email: '',
          password: '',
          role: ['annotator'],
          languages: [],
          skills: []
        });
        setSuccessMessage('User account created successfully!');
        await loadDashboardData(); // Reload data
        
        // Auto-hide success message after 3 seconds
        setTimeout(() => setSuccessMessage(null), 3000);
      } else {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create user');
      }
    } catch (error) {
      console.error('Failed to create user:', error);
      setError(`${error instanceof Error ? error.message : 'Failed to create user. Please try again.'}`);
    } finally {
      setLoading(false);
    }
  };

  // Auto-generate sample ID if empty
  const generateSampleId = () => {
    const timestamp = new Date().toISOString().replace(/[-:T.]/g, '').slice(0, 14);
    const random = Math.random().toString(36).substring(2, 6);
    return `${newTask.data_type}_${timestamp}_${random}`;
  };

  // Fallback hardcoded task types (same as batch form)
  const getHardcodedTaskTypes = (dataType: string) => {
    const taskTypesMap: Record<string, any[]> = {
      text: [
        { value: "text_translation", label: "Translation", icon: "🌐" },
        { value: "text_transliteration", label: "Transliteration", icon: "🔤" },
        { value: "text_transcription", label: "Transcription", icon: "✍️" },
        { value: "text_sentiment_analysis", label: "Sentiment Analysis", icon: "😊" },
        { value: "text_entity_extraction", label: "Entity Extraction", icon: "🏷️" },
        { value: "text_classification", label: "Text Classification", icon: "📂" },
        { value: "text_grammar_correction", label: "Grammar Correction", icon: "✅" },
        { value: "text_summarization", label: "Summarization", icon: "📋" },
        { value: "text_keyword_extraction", label: "Keyword Extraction", icon: "🔑" },
        { value: "text_language_detection", label: "Language Detection", icon: "🌐" }
      ],
      audio: [
        { value: "audio_speech_transcription", label: "Speech Transcription", icon: "🎤" },
        { value: "audio_speaker_identification", label: "Speaker Identification", icon: "👤" },
        { value: "audio_language_detection", label: "Language Detection", icon: "🌐" },
        { value: "audio_translation", label: "Audio Translation", icon: "🔄" },
        { value: "audio_emotion_recognition", label: "Emotion Recognition", icon: "😊" },
        { value: "audio_quality_rating", label: "Quality Rating", icon: "⭐" },
        { value: "audio_noise_assessment", label: "Noise Assessment", icon: "🔊" },
        { value: "audio_music_transcription", label: "Music Transcription", icon: "🎵" },
        { value: "audio_sound_classification", label: "Sound Classification", icon: "🔊" }
      ],
      image: [
        { value: "image_object_detection", label: "Object Detection", icon: "🎯" },
        { value: "image_classification", label: "Image Classification", icon: "📂" },
        { value: "image_captioning", label: "Image Captioning", icon: "💭" },
        { value: "image_ocr_extraction", label: "OCR Text Extraction", icon: "📝" },
        { value: "image_facial_recognition", label: "Facial Recognition", icon: "👤" },
        { value: "image_scene_description", label: "Scene Description", icon: "🌄" },
        { value: "image_color_analysis", label: "Color Analysis", icon: "🎨" },
        { value: "image_quality_assessment", label: "Quality Assessment", icon: "⭐" },
        { value: "image_content_moderation", label: "Content Moderation", icon: "🛡️" }
      ],
      video: [
        { value: "video_transcription", label: "Video Transcription", icon: "📝" },
        { value: "video_action_recognition", label: "Action Recognition", icon: "🏃" },
        { value: "video_object_tracking", label: "Object Tracking", icon: "🎯" },
        { value: "video_scene_segmentation", label: "Scene Segmentation", icon: "✂️" },
        { value: "video_subtitle_creation", label: "Subtitle Creation", icon: "📺" },
        { value: "video_classification", label: "Video Classification", icon: "📂" },
        { value: "video_face_detection", label: "Face Detection", icon: "👤" },
        { value: "video_motion_analysis", label: "Motion Analysis", icon: "📊" },
        { value: "video_summarization", label: "Video Summarization", icon: "📋" }
      ]
    };
    return taskTypesMap[dataType] || [];
  };

  // Fetch available task types for a project
  const fetchProjectTaskTypes = async (projectId: string) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${API_BASE_URL}/admin/projects/${projectId}/task-types`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        console.log('Fetched task types:', data.task_types);
        setAvailableTaskTypes(data.task_types || []);
      } else {
        console.error('Failed to fetch task types, using fallback');
        // Fallback to hardcoded types based on project data type
        const project = projects.find(p => (p.id || p.project_id) === projectId);
        if (project && project.data_types && project.data_types.length > 0) {
          const fallbackTypes = getHardcodedTaskTypes(project.data_types[0]);
          setAvailableTaskTypes(fallbackTypes);
        }
      }
    } catch (error) {
      console.error('Error fetching task types:', error);
      // Fallback to hardcoded types based on project data type
      const project = projects.find(p => (p.id || p.project_id) === projectId);
      if (project && project.data_types && project.data_types.length > 0) {
        const fallbackTypes = getHardcodedTaskTypes(project.data_types[0]);
        setAvailableTaskTypes(fallbackTypes);
      }
    }
  };

  const handleCreateTask = async () => {
    try {
      // Validate required fields
      if (!newTask.title.trim()) {
        setError('Task title is required');
        return;
      }
      
      if (!newTask.description.trim()) {
        setError('Task description is required');
        return;
      }
      
      if (!newTask.project_id) {
        setError('Project must be selected');
        return;
      }
      
      if (!newTask.task_types || newTask.task_types.length === 0) {
        setError('At least one annotation task type must be selected');
        return;
      }
      
      if (!newTask.files || newTask.files.length === 0) {
        if (!newTask.content.trim() && newTask.data_type === 'text') {
          setError('Either upload files or provide text content');
          return;
        } else if (newTask.data_type !== 'text') {
          setError('Files must be uploaded for this data type');
          return;
        }
      }
      
      // Clear any previous errors
      setError(null);
      
      // Auto-generate sample ID if empty
      const sampleId = newTask.sample_id.trim() || generateSampleId();
      
      const token = localStorage.getItem('token');
      
      // Handle file uploads first if any files are selected
      let uploadedFiles = [];
      if (newTask.files && newTask.files.length > 0) {
        const formData = new FormData();
        newTask.files.forEach(file => {
          formData.append('files', file);
        });
        formData.append('project_id', newTask.project_id);
        
        const uploadResponse = await fetch(`${API_BASE_URL}/admin/tasks/upload-files`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`
          },
          body: formData
        });
        
        if (uploadResponse.ok) {
          const uploadResult = await uploadResponse.json();
          uploadedFiles = uploadResult.files || [];
          console.log('Files uploaded:', uploadedFiles);
        } else {
          throw new Error('Failed to upload files');
        }
      }
      
      // Create task with file information
      const taskData = { 
        ...newTask,
        sample_id: sampleId,
        task_types: newTask.task_types,
        uploaded_files: uploadedFiles,
        file_paths: uploadedFiles.map((file: any) => file.file_path),
        file_path: uploadedFiles.length > 0 ? uploadedFiles[0].file_path : ''
      };
      // Remove files array as it's not needed in the API call
      const { files, ...taskDataWithoutFiles } = taskData;
      
      const response = await fetch(`${API_BASE_URL}/admin/tasks`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(taskDataWithoutFiles)
      });

      if (response.ok) {
        const result = await response.json();
        console.log('Task created:', result);
        
        // Add the new task to the local state
        const newTaskData = result.task || result;
        setTasks(prev => [...prev, newTaskData]);
        
        // Update project task count
        setProjects(prev => prev.map(project => 
          (project.id === newTask.project_id || project.project_id === newTask.project_id)
            ? { ...project, tasks_created: (project.tasks_created || 0) + 1 }
            : project
        ));
        
        setTaskDialog(false);
        setSuccessMessage('Task created successfully!');
        setNewTask({
          title: '',
          description: '',
          task_type: 'text_translation',
          task_types: [],
          project_id: '',
          priority: 'medium',
          sample_id: '',
          data_type: 'text',
          content: '',
          file_path: '',
          gold_standard: false,
          required_annotations: ['classification'],
          requires_validation: true,
          files: []
        });
        
        // Auto-hide success message after 3 seconds
        setTimeout(() => setSuccessMessage(null), 3000);
      } else {
        const errorData = await response.json().catch(() => ({ detail: 'Unknown server error' }));
        console.error('Response error:', errorData);
        
        if (response.status === 422 && errorData.detail) {
          if (Array.isArray(errorData.detail)) {
            const validationErrors = errorData.detail.map((err: any) => {
              const field = err.loc ? err.loc[err.loc.length - 1] : 'field';
              return `${field}: ${err.msg}`;
            }).join(', ');
            throw new Error(`Validation error: ${validationErrors}`);
          } else {
            throw new Error(`Validation error: ${errorData.detail}`);
          }
        } else if (response.status === 403) {
          throw new Error('Access denied. Admin permissions required.');
        } else if (response.status === 401) {
          throw new Error('Authentication required. Please log in again.');
        } else {
          throw new Error(`Server error: ${response.status} - ${errorData.detail || 'Unknown error'}`);
        }
      }
    } catch (error) {
      console.error('Failed to create task:', error);
      setSuccessMessage(null);
      setError(`${error instanceof Error ? error.message : 'Failed to create task. Please try again.'}`);
    }
  };

  const handleCreateBatch = async () => {
    try {
      // Validate required fields
      if (!newBatch.name.trim()) {
        setError('Batch name is required');
        return;
      }
      
      if (!newBatch.description.trim()) {
        setError('Batch description is required');
        return;
      }
      
      if (!newBatch.project_id) {
        setError('Project selection is required');
        return;
      }
      
      if (!newBatch.task_types || newBatch.task_types.length === 0) {
        setError('At least one task type must be selected');
        return;
      }
      
      if (!newBatch.files || newBatch.files.length === 0) {
        setError('Files must be uploaded for batch creation');
        return;
      }
      
      if (newBatch.files.length !== newBatch.num_tasks) {
        setError(`Number of files (${newBatch.files.length}) must match number of tasks (${newBatch.num_tasks})`);
        return;
      }
      
      // Clear any previous errors
      setError(null);
      
      const batchData = {
        name: newBatch.name,
        description: newBatch.description,
        project_id: newBatch.project_id,
        data_type: newBatch.data_type,
        task_types: newBatch.task_types,
        num_tasks: newBatch.num_tasks,
        priority: 'medium'
      };
      
      const token = localStorage.getItem('token');
      
      const response = await fetch(`${API_BASE_URL}/admin/batches`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(batchData)
      });

      if (response.ok) {
        const result = await response.json();
        console.log('Batch created:', result);
        
        // Add the new batch to the local state
        const newBatchData = result.batch || result;
        setBatches(prev => [...prev, newBatchData]);
        
        // Update project batch count
        const projectId = batchData.project_id;
        setProjects(prev => prev.map(project => 
          (project.id === projectId || project.project_id === projectId)
            ? { ...project, batches_created: (project.batches_created || 0) + 1 }
            : project
        ));
        
        setBatchDialog(false);
        setSuccessMessage('Batch created successfully!');
        setNewBatch({
          name: '',
          description: '',
          project_id: '',
          data_type: 'text',
          task_types: [],
          num_tasks: 10,
          files: []
        });
        
        // Auto-hide success message after 3 seconds
        setTimeout(() => setSuccessMessage(null), 3000);
      } else {
        throw new Error('Failed to create batch');
      }
    } catch (error) {
      console.error('Failed to create batch:', error);
      setSuccessMessage(null);
      setError(`${error instanceof Error ? error.message : 'Failed to create batch. Please try again.'}`);
    }
  };

  const handleCreateProject = async () => {
    try {
      // Validate required fields
      if (!newProject.title.trim()) {
        setError('Project title is required');
        return;
      }
      
      if (!newProject.data_types.length) {
        setError('At least one data type must be selected');
        return;
      }
      
      // Clear any previous errors
      setError(null);
      
      // API call to create project
      const token = localStorage.getItem('token');
      
      // Check if user is authenticated
      if (!token) {
        setError('You must be logged in to create projects. Please log in again.');
        return;
      }
      
      // Test backend connectivity first
      const isConnected = await testBackendConnection();
      if (!isConnected) {
        setError('Cannot connect to backend server. Please ensure the server is running on port 8001.');
        return;
      }
      
      // Prepare data for API - handle empty deadline
      const projectData = {
        ...newProject,
        deadline: newProject.deadline ? new Date(newProject.deadline).toISOString() : null
      };
      
      // Remove null/empty fields
      const cleanedData = Object.fromEntries(
        Object.entries(projectData).filter(([_, v]) => v !== null && v !== '')
      );
      
      console.log('Creating project with data:', cleanedData);
      console.log('Using token:', token ? `${token.substring(0, 20)}...` : 'NO TOKEN');
      
      const response = await fetch(`${API_BASE_URL}/admin/projects`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(cleanedData)
      });

      console.log('Response status:', response.status);
      
      if (response.ok) {
        const result = await response.json();
        console.log('Project created:', result);
        
        // Add the new project to the local state
        const newProjectData = result.project || result;
        setProjects(prev => [...prev, {
          ...newProjectData,
          tasks_created: 0,
          total_tasks: 0,
          progress: 0
        }]);
        
        setProjectDialog(false);
        setSuccessMessage('Project created successfully!');
        setError(null);
        setNewProject({
          title: '',
          description: '',
          data_types: ['text'],
          guidelines: '',
          requirements: '',
          quality_threshold: 0.8,
          deadline: '',
          languages: ['en'],
          status: 'active'
        });
        
        // Auto-hide success message after 3 seconds
        setTimeout(() => setSuccessMessage(null), 3000);
      } else {
        const errorData = await response.json().catch(() => ({ detail: 'Unknown server error' }));
        console.error('Response error:', errorData);
        
        // Handle validation errors more user-friendly
        if (response.status === 422 && errorData.detail) {
          if (Array.isArray(errorData.detail)) {
            const validationErrors = errorData.detail.map((err: any) => {
              const field = err.loc ? err.loc[err.loc.length - 1] : 'field';
              return `${field}: ${err.msg}`;
            }).join(', ');
            throw new Error(`Validation error: ${validationErrors}`);
          } else {
            throw new Error(`Validation error: ${errorData.detail}`);
          }
        } else if (response.status === 403) {
          throw new Error('Access denied. Admin permissions required.');
        } else if (response.status === 401) {
          throw new Error('Authentication required. Please log in again.');
        } else {
          throw new Error(`Server error: ${response.status} - ${errorData.detail || 'Unknown error'}`);
        }
      }
    } catch (error) {
      console.error('Failed to create project:', error);
      setSuccessMessage(null);
      
      // Provide specific error messages for common issues
      let errorMessage = 'Failed to create project. Please try again.';
      
      if (error instanceof TypeError && error.message.includes('fetch')) {
        errorMessage = 'Cannot connect to server. Please check that the backend server is running on port 8001.';
      } else if (error instanceof Error) {
        errorMessage = error.message;
      }
      
      setError(errorMessage);
    }
  };

  // Project Edit Handler
  const handleEditProject = async () => {
    if (!selectedProject) return;
    
    try {
      setLoading(true);
      setError(null);
      
      const token = localStorage.getItem('token');
      
      // Get project ID - backend returns 'id' field
      const projectId = selectedProject.id;
      console.log('Updating project:', {
        selectedProject: selectedProject,
        projectId: projectId,
        _id: selectedProject._id,
        id: selectedProject.id
      });
      
      if (!projectId) {
        setError('Project ID is missing. Cannot update project.');
        return;
      }
      
      // Prepare data for API - handle empty deadline
      const projectData = {
        ...selectedProject,
        deadline: selectedProject.deadline ? new Date(selectedProject.deadline).toISOString() : null
      };
      
      // Remove null/empty fields and internal fields
      const cleanedData = Object.fromEntries(
        Object.entries(projectData).filter(([key, value]) => 
          value !== null && 
          value !== '' && 
          !['_id', 'id', 'created_at', 'updated_at', 'tasks_created', 'total_tasks', 'progress'].includes(key)
        )
      );
      
      console.log('Sending update data:', cleanedData);
      
      const response = await fetch(`${API_BASE_URL}/admin/projects/${projectId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(cleanedData)
      });

      if (response.ok) {
        const result = await response.json();
        
        // Update the project in local state
        setProjects(prev => prev.map(project => 
          (project._id || project.id) === (selectedProject._id || selectedProject.id) 
            ? { ...result.project || result, tasks_created: project.tasks_created, total_tasks: project.total_tasks, progress: project.progress }
            : project
        ));
        
        setEditProjectDialog(false);
        setSelectedProject(null);
        setSuccessMessage('Project updated successfully!');
        setTimeout(() => setSuccessMessage(null), 3000);
      } else {
        const errorData = await response.json().catch(() => ({ detail: 'Unknown server error' }));
        throw new Error(errorData.detail || 'Failed to update project');
      }
    } catch (error) {
      console.error('Failed to edit project:', error);
      setError(`${error instanceof Error ? error.message : 'Failed to update project. Please try again.'}`);
    } finally {
      setLoading(false);
    }
  };

  // Project Delete Handler
  const handleDeleteProject = async () => {
    if (!selectedProject) return;
    
    // Verify project name matches
    if (deleteConfirmation.projectName !== (selectedProject.title || selectedProject.name)) {
      setError('Project name does not match. Please type the exact project name.');
      return;
    }
    
    // Check if admin password is provided
    if (!deleteConfirmation.adminPassword.trim()) {
      setError('Admin password is required for project deletion.');
      return;
    }
    
    try {
      setLoading(true);
      setError(null);
      
      const token = localStorage.getItem('token');
      
      const response = await fetch(`${API_BASE_URL}/admin/projects/${selectedProject._id || selectedProject.id}`, {
        method: 'DELETE',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          admin_password: deleteConfirmation.adminPassword
        })
      });

      if (response.ok) {
        // Remove project from local state
        setProjects(prev => prev.filter(project => 
          (project._id || project.id) !== (selectedProject._id || selectedProject.id)
        ));
        
        setDeleteProjectDialog(false);
        setSelectedProject(null);
        setDeleteConfirmation({ projectName: '', adminPassword: '' });
        setSuccessMessage('Project deleted successfully!');
        setTimeout(() => setSuccessMessage(null), 3000);
      } else {
        const errorData = await response.json().catch(() => ({ detail: 'Unknown server error' }));
        if (response.status === 403) {
          throw new Error('Invalid admin password or insufficient permissions.');
        } else {
          throw new Error(errorData.detail || 'Failed to delete project');
        }
      }
    } catch (error) {
      console.error('Failed to delete project:', error);
      setError(`${error instanceof Error ? error.message : 'Failed to delete project. Please try again.'}`);
    } finally {
      setLoading(false);
    }
  };

  const renderOverviewPanel = () => (
    <Box>
      <Typography variant="h6" gutterBottom>
        Admin Workflow Overview
      </Typography>
      <Alert severity="info" sx={{ mb: 3 }}>
        <Typography variant="body2">
          <strong>Admin Workflow:</strong> 1) Create Project → 2) Add Tasks/Batches → 3) Assign Annotators/Validators → 4) Monitor Progress
        </Typography>
      </Alert>
      
      <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
        <Box flex={1}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="subtitle1" gutterBottom>
              Quick Actions
            </Typography>
            <Stack spacing={2}>
              <Button
                variant="contained"
                startIcon={<Add />}
                onClick={() => setTabValue(1)}
                fullWidth
              >
                Create New Project
              </Button>
              <Button
                variant="outlined"
                startIcon={<Assignment />}
                onClick={() => setTabValue(2)}
                fullWidth
              >
                Manage Tasks & Batches
              </Button>
              <Button
                variant="outlined"
                startIcon={<AssignmentInd />}
                onClick={() => setTabValue(3)}
                fullWidth
              >
                Assign Users
              </Button>
            </Stack>
          </Paper>
        </Box>
        <Box flex={1}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="subtitle1" gutterBottom>
              System Status
            </Typography>
            <Stack spacing={2}>
              <Box display="flex" justifyContent="space-between">
                <Typography>Database</Typography>
                <Chip label="Connected" color="success" size="small" />
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>Storage</Typography>
                <Chip label="Available" color="success" size="small" />
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>API</Typography>
                <Chip label="Healthy" color="success" size="small" />
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>Active Projects</Typography>
                <Typography fontWeight="bold">{dashboardStats?.active_projects || 0}</Typography>
              </Box>
            </Stack>
          </Paper>
        </Box>
      </Stack>
    </Box>
  );

  const renderProjectsPanel = () => (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">Project Management</Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => setProjectDialog(true)}
        >
          Create New Project
        </Button>
      </Box>
      
      <Alert severity="info" sx={{ mb: 3 }}>
        <Typography variant="body2">
          Step 1: Create projects with data types and quality standards. Annotation types will be defined when creating tasks and batches.
        </Typography>
      </Alert>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Project ID</TableCell>
              <TableCell>Project Name</TableCell>
              <TableCell>Data Types</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Tasks Created</TableCell>
              <TableCell>Batches Created</TableCell>
              <TableCell>Progress</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {projects.length === 0 ? (
              <TableRow>
                <TableCell colSpan={8} align="center">
                  <Typography color="text.secondary" sx={{ py: 4 }}>
                    No projects created yet. Click "Create New Project" to get started.
                  </Typography>
                </TableCell>
              </TableRow>
            ) : (
              projects.map((project) => (
                <TableRow key={project.id || project.project_id}>
                  <TableCell>
                    <Typography variant="body2" fontFamily="monospace">
                      {project.project_id || project.id}
                    </Typography>
                  </TableCell>
                  <TableCell>{project.title}</TableCell>
                  <TableCell>
                    <Stack direction="row" spacing={0.5} flexWrap="wrap">
                      {(project.data_types || []).map((type: string) => (
                        <Chip key={type} label={type} size="small" />
                      ))}
                    </Stack>
                  </TableCell>
                  <TableCell>
                    <Chip 
                      label={project.status} 
                      color={
                        project.status === 'active' ? 'success' : 
                        project.status === 'draft' ? 'warning' : 
                        project.status === 'paused' ? 'error' : 'default'
                      } 
                      size="small" 
                    />
                  </TableCell>
                  <TableCell>{project.tasks_created || 0}</TableCell>
                  <TableCell>{project.batches_created || 0}</TableCell>
                  <TableCell>{project.progress || 0}%</TableCell>
                  <TableCell>
                    <Stack direction="row" spacing={1}>
                      <Button 
                        size="small" 
                        startIcon={<Assignment />}
                        onClick={() => {
                          setNewTask(prev => ({ ...prev, project_id: project.project_id || project.id }));
                          setTabValue(2);
                        }}
                      >
                        Add Tasks
                      </Button>
                      <Button 
                        size="small" 
                        startIcon={<Edit />}
                        onClick={() => {
                          setSelectedProject(project);
                          setEditProjectDialog(true);
                        }}
                      >
                        Edit
                      </Button>
                      <Button 
                        size="small" 
                        startIcon={<Delete />}
                        color="error"
                        onClick={() => {
                          setSelectedProject(project);
                          setDeleteProjectDialog(true);
                        }}
                      >
                        Delete
                      </Button>
                    </Stack>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  );

  const renderTasksBatchesPanel = () => (
    <Box>
      <Alert severity="info" sx={{ mb: 3 }}>
        <Typography variant="body2">
          Step 2: Manage tasks, batches, and user assignments. Create individual tasks or batches for efficient workflow management.
        </Typography>
      </Alert>

      {/* Task Management Overview */}
      <Paper sx={{ p: 3, mb: 4 }}>
        <Typography variant="h6" gutterBottom>
          Task Management Overview
        </Typography>
        <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
          <Card sx={{ flex: 1 }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography color="textSecondary" gutterBottom>
                Total Tasks
              </Typography>
              <Typography variant="h4" color="primary.main">
                {tasks.length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                All created tasks
              </Typography>
            </CardContent>
          </Card>
          <Card sx={{ flex: 1 }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography color="textSecondary" gutterBottom>
                Assigned Tasks
              </Typography>
              <Typography variant="h4" color="info.main">
                {tasks.filter(t => t.assigned_users?.length > 0).length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Tasks with assignments
              </Typography>
            </CardContent>
          </Card>
          <Card sx={{ flex: 1 }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography color="textSecondary" gutterBottom>
                Completed Tasks
              </Typography>
              <Typography variant="h4" color="success.main">
                {tasks.filter(t => t.status === 'completed').length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Finished tasks
              </Typography>
            </CardContent>
          </Card>
          <Card sx={{ flex: 1 }}>
            <CardContent sx={{ textAlign: 'center' }}>
              <Typography color="textSecondary" gutterBottom>
                Active Batches
              </Typography>
              <Typography variant="h4" color="warning.main">
                {batches.length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Task batches
              </Typography>
            </CardContent>
          </Card>
        </Stack>
      </Paper>

      {/* Quick Actions */}
      <Paper sx={{ p: 3, mb: 4 }}>
        <Typography variant="h6" gutterBottom>
          Quick Actions
        </Typography>
        <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
          <Box flex={1}>
            <Card elevation={2}>
              <CardContent>
                <Typography variant="h6" gutterBottom display="flex" alignItems="center">
                  <Add sx={{ mr: 1 }} />
                  Individual Tasks
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  Create single tasks for specific annotation work with detailed configuration
                </Typography>
                <Button
                  variant="contained"
                  startIcon={<Add />}
                  onClick={() => setTaskDialog(true)}
                  fullWidth
                  size="large"
                >
                  Create Single Task
                </Button>
              </CardContent>
            </Card>
          </Box>
          <Box flex={1}>
            <Card elevation={2}>
              <CardContent>
                <Typography variant="h6" gutterBottom display="flex" alignItems="center">
                  <Layers sx={{ mr: 1 }} />
                  Task Batches
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  Create multiple similar tasks or upload files in bulk for efficient processing
                </Typography>
                <Button
                  variant="contained"
                  startIcon={<Layers />}
                  onClick={() => setBatchDialog(true)}
                  fullWidth
                  size="large"
                >
                  Create Batch
                </Button>
              </CardContent>
            </Card>
          </Box>
          <Box flex={1}>
            <Card elevation={2}>
              <CardContent>
                <Typography variant="h6" gutterBottom display="flex" alignItems="center">
                  <AssignmentInd sx={{ mr: 1 }} />
                  Assignment Management
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                  Manage user assignments and workload distribution across all tasks
                </Typography>
                <Button
                  variant="outlined"
                  startIcon={<AssignmentInd />}
                  onClick={() => setTabValue(3)}
                  fullWidth
                  size="large"
                >
                  Manage Assignments
                </Button>
              </CardContent>
            </Card>
          </Box>
        </Stack>
      </Paper>

      {/* Tasks & Batches Management Table */}
      <Paper sx={{ p: 2 }}>
        <Box display="flex" justifyContent="space-between" alignItems="center" sx={{ mb: 2 }}>
          <Typography variant="h6">
            Tasks & Batches Management
          </Typography>
          <Stack direction="row" spacing={2}>
            <Button
              variant="outlined"
              size="small"
              startIcon={<Refresh />}
              onClick={loadDashboardData}
            >
              Refresh
            </Button>
            <Button
              variant="contained"
              size="small"
              startIcon={<FileDownload />}
            >
              Export Data
            </Button>
          </Stack>
        </Box>
      
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>ID</TableCell>
                <TableCell>Name/Title</TableCell>
                <TableCell>Type</TableCell>
                <TableCell>Project</TableCell>
                <TableCell>Annotation Type</TableCell>
                <TableCell>Assignment Status</TableCell>
                <TableCell>Task Status</TableCell>
                <TableCell>Priority</TableCell>
                <TableCell>Progress</TableCell>
                <TableCell>Actions</TableCell>
              </TableRow>
            </TableHead>
          <TableBody>
            {tasks.length === 0 && batches.length === 0 ? (
              <TableRow>
                <TableCell colSpan={8} align="center">
                  <Typography color="text.secondary" sx={{ py: 4 }}>
                    No tasks or batches created yet. Create a project first, then add tasks or batches.
                  </Typography>
                </TableCell>
              </TableRow>
            ) : (
              <>
                {tasks.map((task) => (
                  <TableRow key={task.id || task.task_id}>
                    <TableCell>
                      <Typography variant="body2" fontFamily="monospace">
                        {task.task_id || task.id}
                      </Typography>
                    </TableCell>
                    <TableCell>{task.title}</TableCell>
                    <TableCell>
                      <Chip label="Single Task" color="primary" size="small" />
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2" fontFamily="monospace">
                        {task.project_id}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Chip label={task.task_type?.replace('_', ' ') || 'N/A'} size="small" />
                    </TableCell>
                    <TableCell>
                      <Chip
                        label={task.status || 'created'}
                        color={
                          task.status === 'completed' ? 'success' : 
                          task.status === 'assigned' ? 'info' :
                          task.status === 'in_progress' ? 'warning' : 'default'
                        }
                        size="small"
                      />
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={task.priority || 'medium'} 
                        color={
                          task.priority === 'urgent' ? 'error' :
                          task.priority === 'high' ? 'warning' :
                          task.priority === 'low' ? 'success' : 'default'
                        }
                        size="small" 
                      />
                    </TableCell>
                    <TableCell>
                      <Stack direction="row" spacing={1}>
                        <Button 
                          size="small" 
                          startIcon={<Visibility />}
                          onClick={() => {
                            setSelectedTask(task);
                            setTaskDetailsDialog(true);
                          }}
                        >
                          View Details
                        </Button>
                        <Button 
                          size="small" 
                          startIcon={<AssignmentInd />}
                          onClick={() => setTabValue(3)}
                        >
                          Assign
                        </Button>
                        <Button size="small" startIcon={<Edit />}>
                          Edit
                        </Button>
                      </Stack>
                    </TableCell>
                  </TableRow>
                ))}
                {batches.map((batch) => (
                  <TableRow key={batch.id || batch.batch_id}>
                    <TableCell>
                      <Typography variant="body2" fontFamily="monospace">
                        {batch.batch_id || batch.id}
                      </Typography>
                    </TableCell>
                    <TableCell>{batch.name}</TableCell>
                    <TableCell>
                      <Chip label="Batch" color="secondary" size="small" />
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2" fontFamily="monospace">
                        {batch.project_id}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Chip label={batch.task_type?.replace('_', ' ') || 'N/A'} size="small" />
                    </TableCell>
                    <TableCell>
                      <Chip
                        label={batch.status || 'created'}
                        color={
                          batch.status === 'completed' ? 'success' : 
                          batch.status === 'in_progress' ? 'warning' : 'default'
                        }
                        size="small"
                      />
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={batch.priority || 'medium'} 
                        color={
                          batch.priority === 'urgent' ? 'error' :
                          batch.priority === 'high' ? 'warning' :
                          batch.priority === 'low' ? 'success' : 'default'
                        }
                        size="small" 
                      />
                    </TableCell>
                    <TableCell>
                      <Stack direction="row" spacing={1}>
                        <Button 
                          size="small" 
                          startIcon={<AssignmentInd />}
                          onClick={() => setTabValue(3)}
                        >
                          Assign
                        </Button>
                        <Button size="small" startIcon={<Visibility />}>
                          View
                        </Button>
                      </Stack>
                    </TableCell>
                  </TableRow>
                ))}
              </>
            )}
          </TableBody>
        </Table>
      </TableContainer>
      </Paper>
    </Box>
  );

  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  const renderBatchesPanel = () => (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">Batch Management</Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => setBatchDialog(true)}
        >
          Create Batch
        </Button>
      </Box>
      
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Name</TableCell>
              <TableCell>Total Tasks</TableCell>
              <TableCell>Completed</TableCell>
              <TableCell>Progress</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {batches.map((batch) => (
              <TableRow key={batch.id}>
                <TableCell>{batch.name}</TableCell>
                <TableCell>{batch.total_tasks}</TableCell>
                <TableCell>{batch.completed_tasks}</TableCell>
                <TableCell>
                  {Math.round((batch.completed_tasks / batch.total_tasks) * 100)}%
                </TableCell>
                <TableCell>
                  <Chip
                    label={batch.status}
                    color={batch.status === 'completed' ? 'success' : 'primary'}
                    size="small"
                  />
                </TableCell>
                <TableCell>
                  <Button size="small" startIcon={<Visibility />}>
                    View
                  </Button>
                  <Button size="small" startIcon={<Edit />}>
                    Edit
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  );

  const renderAssignmentsPanel = () => (
    <Box>
      <Alert severity="info" sx={{ mb: 3 }}>
        <Typography variant="body2">
          Step 3: Assign annotators and validators to tasks. System can suggest users based on skills, languages, and availability.
        </Typography>
      </Alert>

      <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
        <Typography variant="h6">Smart User Assignment</Typography>
        <Stack direction="row" spacing={2}>
          <Button
            variant="outlined"
            startIcon={<Add />}
            onClick={() => setCreateUserDialog(true)}
          >
            Create Account
          </Button>
          <Button
            variant="outlined"
            startIcon={<Analytics />}
            onClick={() => {/* Auto-suggest based on requirements */}}
          >
            Auto Suggest Users
          </Button>
          <Button
            variant="contained"
            startIcon={<AssignmentInd />}
            onClick={() => setAssignDialog(true)}
          >
            Manual Assignment
          </Button>
        </Stack>
      </Box>
      
      <Stack direction={{ xs: 'column', lg: 'row' }} spacing={3}>
        <Box flex={2}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="subtitle1" gutterBottom>
              Available Users
            </Typography>
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Name</TableCell>
                    <TableCell>Role</TableCell>
                    <TableCell>Skills</TableCell>
                    <TableCell>Languages</TableCell>
                    <TableCell>Availability</TableCell>
                    <TableCell>Current Load</TableCell>
                    <TableCell>Actions</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {availableUsers.map((user) => {
                    // Find workload data for this user
                    const userWorkload = assignmentStats.users_with_workload?.find(
                      (uw: any) => uw.user_id === user.id || uw.username === user.username
                    );
                    const currentLoad = userWorkload ? userWorkload.current_tasks : 0;
                    const maxCapacity = userWorkload ? userWorkload.max_capacity : 20;
                    
                    return (
                      <TableRow key={user.id}>
                        <TableCell>{`${user.fname} ${user.lname}`}</TableCell>
                        <TableCell>
                          <Chip 
                            label={user.role?.join(', ') || 'Annotator'} 
                            color="primary" 
                            size="small" 
                          />
                        </TableCell>
                        <TableCell>
                          {user.skills ? 
                            [...(user.skills.domains || []), ...(user.skills.specializations || [])].join(', ') || 'No skills'
                            : 'No skills'}
                        </TableCell>
                        <TableCell>{user.languages?.join(', ') || 'EN'}</TableCell>
                        <TableCell>
                          <Chip
                            label={user.availability || 'available'}
                            color={(user.availability || 'available') === 'available' ? 'success' : 'warning'}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>
                          <Typography 
                            color={currentLoad >= maxCapacity ? 'error' : 'text.primary'}
                            fontWeight={currentLoad > 0 ? 'bold' : 'normal'}
                          >
                            {currentLoad}/{maxCapacity} tasks
                          </Typography>
                        </TableCell>
                        <TableCell>
                          <Button 
                            size="small" 
                            variant="outlined"
                            disabled={currentLoad >= maxCapacity}
                            onClick={() => {
                              // Open assignment dialog for this user
                              setAssignDialog(true);
                            }}
                          >
                            {currentLoad >= maxCapacity ? 'Full' : 'Assign'}
                          </Button>
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </Box>
        <Box flex={1}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="subtitle1" gutterBottom>
              Assignment Recommendations
            </Typography>
            <Stack spacing={2}>
              {assignmentStats.recommendations && assignmentStats.recommendations.length > 0 ? (
                assignmentStats.recommendations.map((rec: any, index: number) => {
                  const user = availableUsers.find(u => u.id === rec.user_id || u.username === rec.username);
                  const userName = user ? `${user.fname} ${user.lname}` : rec.username || 'Unknown User';
                  
                  return (
                    <Alert 
                      key={index}
                      severity={rec.priority === 'high' ? 'success' : rec.priority === 'medium' ? 'info' : 'warning'}
                    >
                      <Typography variant="body2">
                        <strong>{userName}</strong> - {rec.reason}
                        {rec.score && ` (Score: ${Math.round(rec.score * 100)}%)`}
                      </Typography>
                    </Alert>
                  );
                })
              ) : (
                <Alert severity="info">
                  <Typography variant="body2">
                    No specific recommendations available. All users are available for assignment.
                  </Typography>
                </Alert>
              )}
            </Stack>
          </Paper>
          
          <Paper sx={{ p: 2, mt: 2 }}>
            <Typography variant="subtitle1" gutterBottom>
              Quick Stats
            </Typography>
            <Stack spacing={2}>
              <Box display="flex" justifyContent="space-between">
                <Typography>Total Users</Typography>
                <Typography fontWeight="bold">{availableUsers.length}</Typography>
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>Available Now</Typography>
                <Typography fontWeight="bold" color="success.main">
                  {assignmentStats.available_users_count || availableUsers.filter(u => (u.availability || 'available') === 'available').length}
                </Typography>
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>Active Assignments</Typography>
                <Typography fontWeight="bold" color={assignmentStats.total_active_assignments > 0 ? 'primary.main' : 'text.secondary'}>
                  {assignmentStats.total_active_assignments || 0}
                </Typography>
              </Box>
              <Box display="flex" justifyContent="space-between">
                <Typography>Users with Tasks</Typography>
                <Typography fontWeight="bold" color="info.main">
                  {assignmentStats.users_with_workload?.filter((u: any) => u.current_tasks > 0).length || 0}
                </Typography>
              </Box>
            </Stack>
          </Paper>
        </Box>
      </Stack>
    </Box>
  );

  const renderAnalyticsPanel = () => {
    if (!analyticsData) {
      return (
        <Box>
          <Typography variant="h6" gutterBottom>
            Analytics & Statistics Dashboard
          </Typography>
          <Alert severity="info" sx={{ mb: 3 }}>
            <Typography variant="body2">
              Loading analytics data...
            </Typography>
          </Alert>
        </Box>
      );
    }

    const { project_performance, user_performance, data_processing, quality_metrics } = analyticsData;

    return (
      <Box>
        <Typography variant="h6" gutterBottom>
          Analytics & Statistics Dashboard
        </Typography>
        <Alert severity="info" sx={{ mb: 3 }}>
          <Typography variant="body2">
            Step 4: Monitor all project progress, user performance, and system analytics from this central dashboard.
          </Typography>
        </Alert>

        <Stack spacing={4}>
          {/* Project Analytics */}
          <Paper sx={{ p: 3 }}>
            <Typography variant="subtitle1" gutterBottom>
              Project Performance Overview
            </Typography>
            <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
              <Card sx={{ flex: 1 }}>
                <CardContent>
                  <Typography color="textSecondary" gutterBottom>
                    Total Projects
                  </Typography>
                  <Typography variant="h4">{project_performance.total_projects}</Typography>
                  <Typography variant="body2" color="success.main">
                    +{project_performance.projects_this_month} this month
                  </Typography>
                </CardContent>
              </Card>
              <Card sx={{ flex: 1 }}>
                <CardContent>
                  <Typography color="textSecondary" gutterBottom>
                    Completion Rate
                  </Typography>
                  <Typography variant="h4">{project_performance.completion_rate}%</Typography>
                  <Typography variant="body2" color="success.main">
                    +{project_performance.completion_rate_change}% from last month
                  </Typography>
                </CardContent>
              </Card>
              <Card sx={{ flex: 1 }}>
                <CardContent>
                  <Typography color="textSecondary" gutterBottom>
                    Avg. Task Time
                  </Typography>
                  <Typography variant="h4">{project_performance.avg_task_time}m</Typography>
                  <Typography variant="body2" color="error.main">
                    +{project_performance.time_vs_target}m from target
                  </Typography>
                </CardContent>
              </Card>
              <Card sx={{ flex: 1 }}>
                <CardContent>
                  <Typography color="textSecondary" gutterBottom>
                    Quality Score
                  </Typography>
                  <Typography variant="h4">{project_performance.quality_score}%</Typography>
                  <Typography variant="body2" color="success.main">
                    {project_performance.quality_vs_target === 'above' ? 'Above target' : 'Below target'}
                  </Typography>
                </CardContent>
              </Card>
            </Stack>
          </Paper>

          {/* User Performance Analytics */}
          <Paper sx={{ p: 3 }}>
            <Typography variant="subtitle1" gutterBottom>
              User Performance Analytics
            </Typography>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>User</TableCell>
                    <TableCell>Role</TableCell>
                    <TableCell>Tasks Completed</TableCell>
                    <TableCell>Accuracy</TableCell>
                    <TableCell>Avg. Time/Task</TableCell>
                    <TableCell>Performance</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {user_performance && user_performance.length > 0 ? (
                    user_performance.map((user: any, index: number) => (
                      <TableRow key={index}>
                        <TableCell>{user.name}</TableCell>
                        <TableCell>
                          <Chip 
                            label={user.role.charAt(0).toUpperCase() + user.role.slice(1)} 
                            color="primary" 
                            size="small" 
                          />
                        </TableCell>
                        <TableCell>{user.tasks_completed}</TableCell>
                        <TableCell>{user.accuracy}%</TableCell>
                        <TableCell>{user.avg_time}</TableCell>
                        <TableCell>
                          <Chip 
                            label={user.performance} 
                            color={
                              user.performance === 'Outstanding' ? 'success' : 
                              user.performance === 'Excellent' ? 'success' :
                              user.performance === 'Good' ? 'primary' : 'warning'
                            } 
                            size="small" 
                          />
                        </TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={6} align="center">
                        <Typography color="text.secondary">
                          No user performance data available
                        </Typography>
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>

          {/* System Analytics */}
          <Paper sx={{ p: 3 }}>
            <Typography variant="subtitle1" gutterBottom>
              System & Resource Analytics
            </Typography>
            <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
              <Box flex={1}>
                <Typography variant="subtitle2" gutterBottom>
                  Data Processing Volume
                </Typography>
                <Stack spacing={2}>
                  <Box display="flex" justifyContent="space-between">
                    <Typography>Text Samples Processed</Typography>
                    <Typography fontWeight="bold">{data_processing.text_samples.toLocaleString()}</Typography>
                  </Box>
                  <Box display="flex" justifyContent="space-between">
                    <Typography>Audio Hours Transcribed</Typography>
                    <Typography fontWeight="bold">{data_processing.audio_hours}h</Typography>
                  </Box>
                  <Box display="flex" justifyContent="space-between">
                    <Typography>Images Annotated</Typography>
                    <Typography fontWeight="bold">{data_processing.images_annotated.toLocaleString()}</Typography>
                  </Box>
                  <Box display="flex" justifyContent="space-between">
                    <Typography>Video Minutes Processed</Typography>
                    <Typography fontWeight="bold">{data_processing.video_minutes}m</Typography>
                  </Box>
                </Stack>
              </Box>
              <Box flex={1}>
                <Typography variant="subtitle2" gutterBottom>
                  Quality Metrics
                </Typography>
                <Stack spacing={2}>
                  <Box display="flex" justifyContent="space-between">
                    <Typography>Inter-Annotator Agreement</Typography>
                    <Typography fontWeight="bold" color="success.main">{quality_metrics.inter_annotator_agreement}%</Typography>
                  </Box>
                  <Box display="flex" justifyContent="space-between">
                    <Typography>Validation Pass Rate</Typography>
                    <Typography fontWeight="bold" color="success.main">{quality_metrics.validation_pass_rate}%</Typography>
                  </Box>
                  <Box display="flex" justifyContent="space-between">
                    <Typography>Revision Required</Typography>
                    <Typography fontWeight="bold" color="warning.main">{quality_metrics.revision_required}%</Typography>
                  </Box>
                  <Box display="flex" justifyContent="space-between">
                    <Typography>Rejected Tasks</Typography>
                    <Typography fontWeight="bold" color="error.main">{quality_metrics.rejected_tasks}%</Typography>
                  </Box>
                </Stack>
              </Box>
            </Stack>
          </Paper>
        </Stack>
      </Box>
    );
  };

  if (error) {
    return (
      <DashboardLayout title="Admin Dashboard">
        <Alert severity="error">{error}</Alert>
      </DashboardLayout>
    );
  }

  if (loading) {
    return (
      <DashboardLayout title="Admin Dashboard">
        <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
          <CircularProgress />
        </Box>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout
      title="Admin Dashboard"
      subtitle="Manage tasks, batches, and user assignments"
      showAlert={error || successMessage ? {
        type: error ? 'error' : 'success',
        message: error || successMessage || '',
        onClose: () => {
          setError(null);
          setSuccessMessage(null);
        }
      } : undefined}
    >

      {/* Quick Stats */}
      <Box sx={{ mb: 4 }}>
        <Stack direction={{ xs: 'column', sm: 'row' }} spacing={3} sx={{ mb: 4 }}>
          <Card sx={{ flex: 1, minWidth: 200 }}>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Users
                  </Typography>
                  <Typography variant="h5">
                    {dashboardStats?.total_users || 0}
                  </Typography>
                </Box>
                <Group color="primary" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>

          <Card sx={{ flex: 1, minWidth: 200 }}>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Active Projects
                  </Typography>
                  <Typography variant="h5">
                    {dashboardStats?.active_projects || 0}
                  </Typography>
                </Box>
                <Dashboard color="primary" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>

          <Card sx={{ flex: 1, minWidth: 200 }}>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Pending Tasks
                  </Typography>
                  <Typography variant="h5">
                    {dashboardStats?.pending_tasks || 0}
                  </Typography>
                </Box>
                <Assignment color="warning" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>

          <Card sx={{ flex: 1, minWidth: 200 }}>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Completed
                  </Typography>
                  <Typography variant="h5">
                    {dashboardStats?.completed_annotations || 0}
                  </Typography>
                </Box>
                <Analytics color="success" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Stack>
      </Box>

      {/* Main Content Tabs */}
      <Paper sx={{ width: '100%' }}>
        <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
          <Tabs value={tabValue} onChange={handleTabChange} aria-label="admin dashboard tabs">
            <Tab
              label="Overview"
              icon={<Dashboard />}
              iconPosition="start"
              {...a11yProps(0)}
            />
            <Tab
              label="Projects"
              icon={<Layers />}
              iconPosition="start"
              {...a11yProps(1)}
            />
            <Tab
              label="Tasks & Batches"
              icon={<Assignment />}
              iconPosition="start"
              {...a11yProps(2)}
            />
            <Tab
              label="User Assignment"
              icon={<AssignmentInd />}
              iconPosition="start"
              {...a11yProps(3)}
            />
            <Tab
              label="Analytics & Stats"
              icon={<Analytics />}
              iconPosition="start"
              {...a11yProps(4)}
            />
          </Tabs>
        </Box>

        <TabPanel value={tabValue} index={0}>
          {renderOverviewPanel()}
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          {renderProjectsPanel()}
        </TabPanel>

        <TabPanel value={tabValue} index={2}>
          {renderTasksBatchesPanel()}
        </TabPanel>

        <TabPanel value={tabValue} index={3}>
          {renderAssignmentsPanel()}
        </TabPanel>

        <TabPanel value={tabValue} index={4}>
          {renderAnalyticsPanel()}
        </TabPanel>
      </Paper>

      {/* Create Project Dialog */}
      <Dialog open={projectDialog} onClose={() => setProjectDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>Create New Project</DialogTitle>
        <DialogContent>
          <Stack spacing={3} sx={{ mt: 1 }}>
            <TextField
              label="Project Title"
              fullWidth
              value={newProject.title}
              onChange={(e) => setNewProject({ ...newProject, title: e.target.value })}
              required
            />
            <TextField
              label="Project Description"
              fullWidth
              multiline
              rows={3}
              value={newProject.description}
              onChange={(e) => setNewProject({ ...newProject, description: e.target.value })}
            />
            <FormControl fullWidth>
              <InputLabel>Data Types</InputLabel>
              <Select
                multiple
                value={newProject.data_types}
                label="Data Types"
                onChange={(e) => setNewProject({ ...newProject, data_types: Array.isArray(e.target.value) ? e.target.value : [e.target.value] })}
                renderValue={(selected) => (
                  <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                    {selected.map((value) => (
                      <Chip key={value} label={value} size="small" />
                    ))}
                  </Box>
                )}
              >
                <MenuItem value="text">Text</MenuItem>
                <MenuItem value="audio">Audio</MenuItem>
                <MenuItem value="image">Image</MenuItem>
                <MenuItem value="video">Video</MenuItem>
              </Select>
            </FormControl>
            <TextField
              label="Project Guidelines"
              fullWidth
              multiline
              rows={4}
              value={newProject.guidelines}
              onChange={(e) => setNewProject({ ...newProject, guidelines: e.target.value })}
              placeholder="General project guidelines and quality standards..."
            />
            <TextField
              label="Project Requirements"
              fullWidth
              multiline
              rows={3}
              value={newProject.requirements}
              onChange={(e) => setNewProject({ ...newProject, requirements: e.target.value })}
              placeholder="Special requirements, skills needed, etc..."
            />
            <Stack direction="row" spacing={2}>
              <TextField
                label="Quality Threshold"
                type="number"
                inputProps={{ min: 0, max: 1, step: 0.1 }}
                value={newProject.quality_threshold}
                onChange={(e) => setNewProject({ ...newProject, quality_threshold: parseFloat(e.target.value) })}
                helperText="Minimum accuracy required (0.0 - 1.0)"
              />
              <TextField
                label="Project Deadline"
                type="date"
                InputLabelProps={{ shrink: true }}
                value={newProject.deadline}
                onChange={(e) => setNewProject({ ...newProject, deadline: e.target.value })}
              />
            </Stack>
            <FormControl fullWidth>
              <InputLabel>Status</InputLabel>
              <Select
                value={newProject.status}
                label="Status"
                onChange={(e) => setNewProject({ ...newProject, status: e.target.value })}
              >
                <MenuItem value="draft">Draft</MenuItem>
                <MenuItem value="active">Active</MenuItem>
                <MenuItem value="paused">Paused</MenuItem>
              </Select>
            </FormControl>
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setProjectDialog(false)}>Cancel</Button>
          <Button 
            onClick={handleCreateProject} 
            variant="contained"
            disabled={!newProject.title.trim() || !newProject.data_types.length}
          >
            Create Project
          </Button>
        </DialogActions>
      </Dialog>

      {/* Create Task Dialog */}
      <Dialog open={taskDialog} onClose={() => setTaskDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>Create New Task</DialogTitle>
        <DialogContent>
          <Stack spacing={3} sx={{ mt: 1 }}>
            <TextField
              label="Task Title"
              fullWidth
              value={newTask.title}
              onChange={(e) => setNewTask({ ...newTask, title: e.target.value })}
              placeholder="Enter a descriptive task title"
            />
            
            <TextField
              label="Task Description *"
              fullWidth
              multiline
              rows={3}
              required
              value={newTask.description}
              onChange={(e) => setNewTask({ ...newTask, description: e.target.value })}
              placeholder="Provide clear instructions for annotators (required)"
              helperText="Explain what annotators need to do, any specific guidelines, and expected output format"
            />
            
            {/* Step 0: Project Selection (MOVED TO TOP) */}
            <Box>
              <Typography variant="h6" color="primary" gutterBottom>
                Step 1: Select Project
              </Typography>
              <FormControl fullWidth>
                <InputLabel>Project *</InputLabel>
                <Select
                  value={newTask.project_id}
                  label="Project *"
                  onChange={async (e) => {
                    const projectId = e.target.value;
                    const selectedProject = projects.find(p => (p.id || p.project_id) === projectId);
                    
                    // Set immediate fallback based on project data type
                    let defaultDataType = '';
                    if (selectedProject && selectedProject.data_types && selectedProject.data_types.length > 0) {
                      defaultDataType = selectedProject.data_types[0];
                      // Immediate fallback task types
                      const fallbackTypes = getHardcodedTaskTypes(defaultDataType);
                      console.log('Setting fallback task types for', defaultDataType, fallbackTypes);
                      setAvailableTaskTypes(fallbackTypes);
                    }
                    
                    console.log('Project selected:', selectedProject, 'Default data type:', defaultDataType);
                    
                    // Update task state
                    setNewTask({ 
                      ...newTask, 
                      project_id: projectId,
                      // Set data type to project's default
                      data_type: defaultDataType,
                      task_types: [],
                      task_type: ''
                    });
                    
                    // Fetch available task types for the selected project (this will override fallback if successful)
                    if (projectId) {
                      await fetchProjectTaskTypes(projectId);
                    } else {
                      setAvailableTaskTypes([]);
                    }
                  }}
                  disabled={projects.length === 0}
                >
                  {projects.length === 0 ? (
                    <MenuItem disabled>No projects available - create a project first</MenuItem>
                  ) : (
                    projects.map((project) => (
                      <MenuItem key={project.id || project.project_id} value={project.id || project.project_id}>
                        {project.title || project.name} ({project.project_id || project.id})
                      </MenuItem>
                    ))
                  )}
                </Select>
                {!newTask.project_id && (
                  <Typography variant="caption" color="textSecondary" sx={{ mt: 1 }}>
                    ℹ️ Select a project to continue with task creation
                  </Typography>
                )}
              </FormControl>
            </Box>
            
            {/* Step 2: Data Type (filtered by project) */}
            <Box>
              <Typography variant="h6" color="primary" gutterBottom>
                Step 2: Select Data Type
              </Typography>
              <FormControl fullWidth>
                <InputLabel>Data Type *</InputLabel>
                <Select
                  value={newTask.data_type}
                  label="Data Type *"
                  onChange={async (e) => {
                    const dataType = e.target.value;
                    setNewTask({ 
                      ...newTask, 
                      data_type: dataType,
                      // Reset task types when data type changes
                      task_types: [],
                      task_type: ''
                    });
                    
                    // Load task types based on new data type
                    if (newTask.project_id) {
                      await fetchProjectTaskTypes(newTask.project_id);
                    } else {
                      // Use hardcoded types if no project selected yet
                      const fallbackTypes = getHardcodedTaskTypes(dataType);
                      setAvailableTaskTypes(fallbackTypes);
                    }
                  }}
                  disabled={!newTask.project_id}
                >
                  {(newTask.project_id && projects.find(p => (p.id || p.project_id) === newTask.project_id)?.data_types?.map((dataType: string) => (
                    <MenuItem key={dataType} value={dataType}>
                      {dataType === 'text' && '📝 Text Data'}
                      {dataType === 'audio' && '🎵 Audio Data'}
                      {dataType === 'image' && '🖼️ Image Data'}
                      {dataType === 'video' && '🎥 Video Data'}
                    </MenuItem>
                  ))) || [
                    <MenuItem key="disabled" disabled>Select a project first</MenuItem>
                  ]}
                </Select>
                {!newTask.project_id && (
                  <Typography variant="caption" color="textSecondary" sx={{ mt: 1 }}>
                    ℹ️ Data types will be filtered based on the selected project
                  </Typography>
                )}
              </FormControl>
            </Box>
            
            {/* Step 3: Task Type */}
            <Box>
              <Typography variant="h6" color="primary" gutterBottom>
                Step 3: Choose Annotation Task
              </Typography>
              <FormControl fullWidth>
                <InputLabel>Annotation Task Types *</InputLabel>
                <Select
                  multiple
                  value={newTask.task_types || []}
                  label="Annotation Task Types *"
                  onChange={(e) => setNewTask({ ...newTask, task_types: typeof e.target.value === 'string' ? [e.target.value] : e.target.value })}
                  renderValue={(selected) => {
                    return (selected as string[]).map(value => {
                      const taskType = availableTaskTypes.find(t => t.value === value);
                      return taskType ? `${taskType.icon} ${taskType.label}` : value;
                    }).join(', ');
                  }}
                  disabled={!newTask.project_id || !newTask.data_type}
                >
                  {/* Use API task types if available, otherwise fall back to hardcoded ones */}
                  {availableTaskTypes.length > 0 ? (
                    availableTaskTypes.map((taskType) => (
                      <MenuItem key={taskType.value} value={taskType.value} sx={{ py: 2 }}>
                        <Box>
                          <Typography variant="body1" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                            <span>{taskType.icon}</span>
                            <strong>{taskType.label}</strong>
                          </Typography>
                          {taskType.description && (
                            <Typography variant="body2" color="textSecondary" sx={{ mt: 0.5 }}>
                              {taskType.description}
                            </Typography>
                          )}
                          {taskType.example && (
                            <Typography variant="caption" color="primary" sx={{ fontStyle: 'italic' }}>
                              Example: {taskType.example}
                            </Typography>
                          )}
                        </Box>
                      </MenuItem>
                    ))
                  ) : newTask.data_type ? (
                    /* Fallback to hardcoded task types based on data type */
                    (() => {
                      const hardcodedTypes = getHardcodedTaskTypes(newTask.data_type);
                      return hardcodedTypes.map((taskType) => (
                        <MenuItem key={taskType.value} value={taskType.value}>
                          {taskType.icon} {taskType.label}
                        </MenuItem>
                      ));
                    })()
                  ) : (
                    <MenuItem disabled>
                      {!newTask.project_id ? 'Select a project first' : !newTask.data_type ? 'Select a data type first' : 'Loading task types...'}
                    </MenuItem>
                  )}

                </Select>
                {newTask.project_id && newTask.data_type && (
                  <Typography variant="caption" color="textSecondary" sx={{ mt: 1 }}>
                    ℹ️ {availableTaskTypes.length > 0 ? availableTaskTypes.length : getHardcodedTaskTypes(newTask.data_type).length} task types available for {newTask.data_type} data. Select one or more annotation tasks.
                  </Typography>
                )}
              </FormControl>
            </Box>
            
            {/* Step 4: Upload Files */}
            <Box>
              <Typography variant="h6" color="primary" gutterBottom>
                Step 4: Upload Data Files
              </Typography>
              <Box sx={{ border: '2px dashed #ccc', borderRadius: 2, p: 3, textAlign: 'center' }}>
                <input
                  type="file"
                  multiple
                  accept={
                    newTask.data_type === 'text' ? '.txt,.pdf,.doc,.docx' :
                    newTask.data_type === 'image' ? '.jpg,.jpeg,.png,.gif,.bmp' :
                    newTask.data_type === 'audio' ? '.mp3,.wav,.flac,.ogg' :
                    newTask.data_type === 'video' ? '.mp4,.mov,.avi,.wmv' :
                    '.txt,.pdf,.doc,.docx,.jpg,.jpeg,.png,.gif,.mp3,.wav,.mp4,.mov,.avi'
                  }
                  onChange={(e) => {
                    const files = Array.from(e.target.files || []);
                    setNewTask({ ...newTask, files });
                  }}
                  style={{ marginBottom: '16px', width: '100%' }}
                />
                <Typography variant="body2" color="textSecondary">
                  {newTask.data_type === 'text' && 'Upload text files (.txt, .pdf, .doc, .docx)'}
                  {newTask.data_type === 'image' && 'Upload image files (.jpg, .jpeg, .png, .gif, .bmp)'}
                  {newTask.data_type === 'audio' && 'Upload audio files (.mp3, .wav, .flac, .ogg)'}
                  {newTask.data_type === 'video' && 'Upload video files (.mp4, .mov, .avi, .wmv)'}
                </Typography>
                {newTask.files && newTask.files.length > 0 && (
                  <Typography variant="body2" color="primary" sx={{ mt: 1 }}>
                    ✅ {newTask.files.length} file(s) selected
                  </Typography>
                )}
              </Box>
            </Box>
            
            {/* Auto-generated Sample ID */}
            <Box>
              <TextField
                label="Sample ID (Optional - Auto-generated)"
                fullWidth
                value={newTask.sample_id}
                onChange={(e) => setNewTask({ ...newTask, sample_id: e.target.value })}
                placeholder="Leave empty for auto-generation"
                helperText="🔄 System will auto-generate unique ID like: text_20250911143022_a4b2"
              />
              <Button 
                size="small" 
                onClick={() => setNewTask({ ...newTask, sample_id: generateSampleId() })}
                sx={{ mt: 1 }}
              >
                🎲 Generate Sample ID
              </Button>
            </Box>
            
            {/* Content/Metadata */}
            {newTask.data_type === 'text' && (
              <TextField
                label="Text Content (Optional)"
                fullWidth
                multiline
                rows={4}
                value={newTask.content}
                onChange={(e) => setNewTask({ ...newTask, content: e.target.value })}
                placeholder="Paste text content here if not uploading files"
                helperText="For text tasks: either upload files or paste content here"
              />
            )}
            
            {newTask.data_type !== 'text' && (
              <TextField
                label="Additional Metadata (Optional)"
                fullWidth
                multiline
                rows={2}
                value={newTask.content}
                onChange={(e) => setNewTask({ ...newTask, content: e.target.value })}
                placeholder="Any additional information about the files"
                helperText="Optional: Add context, notes, or metadata about the uploaded files"
              />
            )}
            

            <TextField
              label="File Path (Auto-generated)"
              fullWidth
              value={newTask.file_path}
              placeholder="📁 Auto-generated: uploads/documents/file_20250911_a4b2.docx"
              helperText="🔄 System automatically organizes files by type (documents/images/audio/video)"
              InputProps={{ 
                readOnly: true,
                style: { backgroundColor: '#f5f5f5' }
              }}
            />
            <Box>
              <Typography variant="h6" color="primary" gutterBottom>
                Quality Control Options
              </Typography>
              <Stack spacing={1}>
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={newTask.gold_standard}
                      onChange={(e) => setNewTask({ ...newTask, gold_standard: e.target.checked })}
                    />
                  }
                  label="Gold Standard Task"
                />
                <Typography variant="caption" color="textSecondary" sx={{ ml: 4 }}>
                  ✨ Use for quality control - pre-annotated task to measure annotator accuracy
                </Typography>
                
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={newTask.requires_validation}
                      onChange={(e) => setNewTask({ ...newTask, requires_validation: e.target.checked })}
                    />
                  }
                  label="Requires Validation"
                />
                <Typography variant="caption" color="textSecondary" sx={{ ml: 4 }}>
                  ✅ Task needs to be reviewed by a validator after annotation
                </Typography>
              </Stack>
            </Box>
            <FormControl fullWidth>
              <InputLabel>Priority</InputLabel>
              <Select
                value={newTask.priority}
                label="Priority"
                onChange={(e) => setNewTask({ ...newTask, priority: e.target.value })}
              >
                <MenuItem value="low">Low</MenuItem>
                <MenuItem value="medium">Medium</MenuItem>
                <MenuItem value="high">High</MenuItem>
                <MenuItem value="urgent">Urgent</MenuItem>
              </Select>
            </FormControl>
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setTaskDialog(false)}>Cancel</Button>
          <Button 
            onClick={handleCreateTask} 
            variant="contained"
            disabled={
              !newTask.title.trim() || 
              !newTask.description.trim() ||
              !newTask.project_id || 
              !newTask.task_types?.length ||
              projects.length === 0 ||
              ((newTask.data_type !== 'text') && ((!newTask.files) || (newTask.files.length === 0))) ||
              ((newTask.data_type === 'text') && ((!newTask.files) || (newTask.files.length === 0)) && (!newTask.content.trim()))
            }
          >
            Create Task
          </Button>
        </DialogActions>
      </Dialog>

      {/* Create Batch Dialog */}
      <Dialog open={batchDialog} onClose={() => setBatchDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>Create New Batch</DialogTitle>
        <DialogContent>
          <Alert severity="info" sx={{ mb: 2 }}>
            <Typography variant="body2">
              Create a batch to manage multiple similar tasks together. This is useful for bulk operations.
            </Typography>
          </Alert>
          <Stack spacing={3} sx={{ mt: 1 }}>
            <TextField
              label="Batch Name"
              fullWidth
              placeholder="e.g., Text Classification Batch #1"
              value={newBatch.name}
              onChange={(e) => setNewBatch({ ...newBatch, name: e.target.value })}
              required
            />
            <TextField
              label="Description"
              fullWidth
              multiline
              rows={2}
              placeholder="Brief description of this batch..."
              value={newBatch.description}
              onChange={(e) => setNewBatch({ ...newBatch, description: e.target.value })}
            />
            <FormControl fullWidth>
              <InputLabel>Project</InputLabel>
              <Select
                value={newBatch.project_id}
                label="Project"
                onChange={(e) => setNewBatch({ ...newBatch, project_id: e.target.value })}
                disabled={projects.length === 0}
                required
              >
                {projects.length === 0 ? (
                  <MenuItem disabled>No projects available - create a project first</MenuItem>
                ) : (
                  projects.map((project) => (
                    <MenuItem key={project.id || project.project_id} value={project.id || project.project_id}>
                      {project.title} ({project.project_id || project.id})
                    </MenuItem>
                  ))
                )}
              </Select>
            </FormControl>
            {/* Data Type Selection (filtered by project) */}
            <Box>
              <Typography variant="h6" color="primary" gutterBottom>
                Step 1: Select Data Type
              </Typography>
              <FormControl fullWidth>
                <InputLabel>Data Type *</InputLabel>
                <Select
                  value={newBatch.data_type}
                  label="Data Type *"
                  onChange={(e) => {
                    const dataType = e.target.value;
                    setNewBatch({ 
                      ...newBatch, 
                      data_type: dataType,
                      task_types: [],
                      files: []
                    });
                  }}
                  disabled={!newBatch.project_id}
                >
                  {(newBatch.project_id && projects.find(p => (p.id || p.project_id) === newBatch.project_id)?.data_types?.map((dataType: string) => (
                    <MenuItem key={dataType} value={dataType}>
                      {dataType === 'text' && '📝 Text Data'}
                      {dataType === 'audio' && '🎵 Audio Data'}
                      {dataType === 'image' && '🖼️ Image Data'}
                      {dataType === 'video' && '🎥 Video Data'}
                    </MenuItem>
                  ))) || [
                    <MenuItem key="disabled" disabled>Select a project first</MenuItem>
                  ]}
                </Select>
                {!newBatch.project_id && (
                  <Typography variant="caption" color="textSecondary" sx={{ mt: 1 }}>
                    ℹ️ Data types will be filtered based on the selected project
                  </Typography>
                )}
              </FormControl>
            </Box>
            
            {/* Task Types Selection */}
            <Box>
              <Typography variant="h6" color="primary" gutterBottom>
                Step 2: Choose Annotation Tasks
              </Typography>
              <FormControl fullWidth>
                <InputLabel>Task Types *</InputLabel>
                <Select
                  multiple
                  value={newBatch.task_types}
                  label="Task Types *"
                  onChange={(e) => setNewBatch({ ...newBatch, task_types: typeof e.target.value === 'string' ? [e.target.value] : e.target.value })}
                  renderValue={(selected) => (selected as string[]).join(', ')}
                >
                  {/* Text Tasks */}
                  {newBatch.data_type === 'text' && [
                    <MenuItem key="text_translation" value="text_translation">📝 Translation</MenuItem>,
                    <MenuItem key="text_transliteration" value="text_transliteration">🔤 Transliteration</MenuItem>,
                    <MenuItem key="text_transcription" value="text_transcription">✍️ Transcription</MenuItem>,
                    <MenuItem key="text_sentiment_analysis" value="text_sentiment_analysis">😊 Sentiment Analysis</MenuItem>,
                    <MenuItem key="text_entity_extraction" value="text_entity_extraction">🏷️ Entity Extraction</MenuItem>,
                    <MenuItem key="text_classification" value="text_classification">📂 Text Classification</MenuItem>,
                    <MenuItem key="text_grammar_correction" value="text_grammar_correction">✅ Grammar Correction</MenuItem>,
                    <MenuItem key="text_summarization" value="text_summarization">📋 Summarization</MenuItem>,
                    <MenuItem key="text_keyword_extraction" value="text_keyword_extraction">🔑 Keyword Extraction</MenuItem>,
                    <MenuItem key="text_language_detection" value="text_language_detection">🌐 Language Detection</MenuItem>
                  ]}
                  
                  {/* Audio Tasks */}
                  {newBatch.data_type === 'audio' && [
                    <MenuItem key="audio_speech_transcription" value="audio_speech_transcription">🎤 Speech Transcription</MenuItem>,
                    <MenuItem key="audio_speaker_identification" value="audio_speaker_identification">👤 Speaker Identification</MenuItem>,
                    <MenuItem key="audio_language_detection" value="audio_language_detection">� Language Detection</MenuItem>,
                    <MenuItem key="audio_translation" value="audio_translation">🔄 Audio Translation</MenuItem>,
                    <MenuItem key="audio_emotion_recognition" value="audio_emotion_recognition">� Emotion Recognition</MenuItem>,
                    <MenuItem key="audio_quality_rating" value="audio_quality_rating">⭐ Quality Rating</MenuItem>,
                    <MenuItem key="audio_noise_assessment" value="audio_noise_assessment">🔊 Noise Assessment</MenuItem>,
                    <MenuItem key="audio_music_transcription" value="audio_music_transcription">🎵 Music Transcription</MenuItem>,
                    <MenuItem key="audio_sound_classification" value="audio_sound_classification">� Sound Classification</MenuItem>
                  ]}
                  
                  {/* Image Tasks */}
                  {newBatch.data_type === 'image' && [
                    <MenuItem key="image_object_detection" value="image_object_detection">🎯 Object Detection</MenuItem>,
                    <MenuItem key="image_classification" value="image_classification">📂 Image Classification</MenuItem>,
                    <MenuItem key="image_captioning" value="image_captioning">💭 Image Captioning</MenuItem>,
                    <MenuItem key="image_ocr_extraction" value="image_ocr_extraction">📝 OCR Text Extraction</MenuItem>,
                    <MenuItem key="image_facial_recognition" value="image_facial_recognition">👤 Facial Recognition</MenuItem>,
                    <MenuItem key="image_scene_description" value="image_scene_description">🌄 Scene Description</MenuItem>,
                    <MenuItem key="image_color_analysis" value="image_color_analysis">🎨 Color Analysis</MenuItem>,
                    <MenuItem key="image_quality_assessment" value="image_quality_assessment">⭐ Quality Assessment</MenuItem>,
                    <MenuItem key="image_content_moderation" value="image_content_moderation">🛡️ Content Moderation</MenuItem>
                  ]}
                  
                  {/* Video Tasks */}
                  {newBatch.data_type === 'video' && [
                    <MenuItem key="video_transcription" value="video_transcription">📝 Video Transcription</MenuItem>,
                    <MenuItem key="video_action_recognition" value="video_action_recognition">🏃 Action Recognition</MenuItem>,
                    <MenuItem key="video_object_tracking" value="video_object_tracking">🎯 Object Tracking</MenuItem>,
                    <MenuItem key="video_scene_segmentation" value="video_scene_segmentation">✂️ Scene Segmentation</MenuItem>,
                    <MenuItem key="video_subtitle_creation" value="video_subtitle_creation">📺 Subtitle Creation</MenuItem>,
                    <MenuItem key="video_classification" value="video_classification">📂 Video Classification</MenuItem>,
                    <MenuItem key="video_face_detection" value="video_face_detection">👤 Face Detection</MenuItem>,
                    <MenuItem key="video_motion_analysis" value="video_motion_analysis">📊 Motion Analysis</MenuItem>,
                    <MenuItem key="video_summarization" value="video_summarization">📋 Video Summarization</MenuItem>
                  ]}
                </Select>
              </FormControl>
            </Box>
            <TextField
              label="Number of Tasks"
              type="number"
              inputProps={{ min: 1, max: 1000 }}
              value={newBatch.num_tasks}
              onChange={(e) => setNewBatch({ ...newBatch, num_tasks: parseInt(e.target.value) })}
              helperText={`📊 Create ${newBatch.num_tasks} tasks in this batch. You must upload exactly ${newBatch.num_tasks} ${newBatch.data_type} files.`}
            />
            
            {/* File Upload with Count Validation */}
            <Box>
              <Typography variant="h6" color="primary" gutterBottom>
                Step 3: Upload Files (Must match task count)
              </Typography>
              <Alert severity="info" sx={{ mb: 2 }}>
                <Typography variant="body2">
                  📁 Upload exactly <strong>{newBatch.num_tasks}</strong> {newBatch.data_type} files. Each file will become a separate task.
                </Typography>
              </Alert>
              <Box sx={{ border: '2px dashed #ccc', borderRadius: 2, p: 3, textAlign: 'center' }}>
                <input
                  type="file"
                  multiple
                  accept={
                    newBatch.data_type === 'text' ? '.txt,.pdf,.doc,.docx' :
                    newBatch.data_type === 'image' ? '.jpg,.jpeg,.png,.gif,.bmp' :
                    newBatch.data_type === 'audio' ? '.mp3,.wav,.flac,.ogg' :
                    newBatch.data_type === 'video' ? '.mp4,.mov,.avi,.wmv' :
                    '.txt,.pdf,.doc,.docx,.jpg,.jpeg,.png,.gif,.mp3,.wav,.mp4,.mov,.avi'
                  }
                  onChange={(e) => {
                    const files = Array.from(e.target.files || []);
                    setNewBatch({ ...newBatch, files });
                  }}
                  style={{ marginBottom: '16px', width: '100%' }}
                />
                <Typography variant="body2" color="textSecondary">
                  {newBatch.data_type === 'text' && 'Upload text files (.txt, .pdf, .doc, .docx)'}
                  {newBatch.data_type === 'image' && 'Upload image files (.jpg, .jpeg, .png, .gif, .bmp)'}
                  {newBatch.data_type === 'audio' && 'Upload audio files (.mp3, .wav, .flac, .ogg)'}
                  {newBatch.data_type === 'video' && 'Upload video files (.mp4, .mov, .avi, .wmv)'}
                </Typography>
                {newBatch.files && newBatch.files.length > 0 && (
                  <Box sx={{ mt: 2 }}>
                    <Typography variant="body2" color={newBatch.files.length === newBatch.num_tasks ? "success.main" : "error.main"}>
                      {newBatch.files.length === newBatch.num_tasks ? "✅" : "⚠️"} {newBatch.files.length} file(s) selected 
                      {newBatch.files.length !== newBatch.num_tasks && ` (Need ${newBatch.num_tasks})`}
                    </Typography>
                  </Box>
                )}
              </Box>
            </Box>
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setBatchDialog(false)}>Cancel</Button>
          <Button 
            onClick={handleCreateBatch} 
            variant="contained" 
            disabled={
              !newBatch.name.trim() || 
              !newBatch.description.trim() ||
              !newBatch.project_id || 
              !newBatch.task_types?.length ||
              projects.length === 0 ||
              !newBatch.files?.length ||
              newBatch.files.length !== newBatch.num_tasks
            }
          >
            Create Batch ({newBatch.files?.length || 0}/{newBatch.num_tasks} files)
          </Button>
        </DialogActions>
      </Dialog>

      {/* Assign Users Dialog */}
      <Dialog open={assignDialog} onClose={() => setAssignDialog(false)} maxWidth="lg" fullWidth>
        <DialogTitle>
          <Box display="flex" alignItems="center" justifyContent="space-between">
            <Typography variant="h6">Smart User Assignment</Typography>
            <Chip 
              label={`${tasks.filter(t => t.assigned_users?.length > 0).length} of ${tasks.length} tasks assigned`}
              color={tasks.filter(t => t.assigned_users?.length > 0).length === tasks.length ? "success" : "warning"}
            />
          </Box>
        </DialogTitle>
        <DialogContent>
          <Alert severity="info" sx={{ mb: 3 }}>
            <Typography variant="body2">
              Smart assignment considers user workload, skills, availability, and task requirements for optimal distribution.
            </Typography>
          </Alert>

          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
            {/* User Workload and Task Assignment */}
            <Box sx={{ display: 'flex', gap: 3, flexDirection: { xs: 'column', md: 'row' } }}>
              {/* User Workload Overview */}
              <Box sx={{ flex: 1 }}>
              <Card>
                <CardHeader title="User Workload Overview" />
                <CardContent>
                  <Box sx={{ maxHeight: 300, overflow: 'auto' }}>
                    {(() => {
                      console.log('Available users in assignment dialog:', availableUsers);
                      const filteredUsers = (availableUsers || []).filter((u: any) => u?.role?.some((r: any) => ['annotator', 'validator', 'reviewer'].includes(r)));
                      console.log('Filtered users:', filteredUsers);
                      return filteredUsers;
                    })().map((user: any) => {
                      const userTasks = tasks.filter(t => t.assigned_users?.includes(user.id) || t.assigned_users?.includes(user.username));
                      const completedTasks = userTasks.filter(t => t.status === 'completed').length;
                      const workload = userTasks.length;
                      const workloadColor = workload === 0 ? 'success' : workload < 3 ? 'warning' : 'error';
                      
                      return (
                        <Box key={user.id} sx={{ mb: 2, p: 2, border: '1px solid #e0e0e0', borderRadius: 1 }}>
                          <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                            <Typography variant="subtitle2">
                              {user.fname} {user.lname}
                            </Typography>
                            <Chip 
                              label={`${workload} tasks`}
                              color={workloadColor}
                              size="small"
                            />
                          </Box>
                          <Typography variant="body2" color="text.secondary" gutterBottom>
                            {(user.role || []).join(', ')} • {(user.languages || user.skills?.languages || []).join(', ') || 'No languages'}
                          </Typography>
                          <LinearProgress 
                            variant="determinate" 
                            value={workload > 0 ? (completedTasks / workload) * 100 : 0}
                            sx={{ height: 6, borderRadius: 3 }}
                          />
                          <Typography variant="caption" color="text.secondary">
                            {completedTasks}/{workload} completed
                          </Typography>
                        </Box>
                      );
                    })}
                  </Box>
                </CardContent>
              </Card>
              </Box>

              {/* Task Assignment Interface */}
              <Box sx={{ flex: 1 }}>
              <Card>
                <CardHeader 
                  title="Task Assignment" 
                  action={
                    <Button 
                      startIcon={<AutoAwesome />}
                      onClick={async () => {
                        try {
                          console.log('AUTO ASSIGN: Button clicked');
                          setLoading(true);
                          const token = localStorage.getItem('token');
                          console.log('AUTO ASSIGN: Token:', token ? 'Found' : 'Missing');
                          
                          // Smart auto-assignment logic
                          const smartUsers = (availableUsers || []).filter((u: any) =>
                            u?.role?.some?.((r: any) => ['annotator', 'validator'].includes(r))
                          );
                          console.log('AUTO ASSIGN: Smart users found:', smartUsers.length);
                          
                          const unassignedTasks = tasks.filter(t => !t.assigned_to && !t.assigned_users?.length);
                          console.log('AUTO ASSIGN: Unassigned tasks found:', unassignedTasks.length);
                          
                          if (smartUsers.length === 0) {
                            setError('No available annotators or validators found');
                            return;
                          }
                          
                          if (unassignedTasks.length === 0) {
                            setSuccessMessage('All tasks are already assigned!');
                            return;
                          }
                          
                          // Distribute tasks evenly among users and save to database
                          let assignmentCount = 0;
                          for (let i = 0; i < unassignedTasks.length; i++) {
                            const task = unassignedTasks[i];
                            const user = smartUsers[i % smartUsers.length];
                            
                            if (user && task.id) {
                              try {
                                console.log(`AUTO ASSIGN: Assigning task ${task.id} to ${user.username}`);
                                const response = await fetch(`${API_BASE_URL}/tasks/${task.id}/assign`, {
                                  method: 'POST',
                                  headers: {
                                    'Content-Type': 'application/json',
                                    'Authorization': `Bearer ${token}`
                                  },
                                  body: JSON.stringify({
                                    user_id: user.id,
                                    assignment_type: 'bound', // or 'freelance' based on preference
                                    deadline: null // optional deadline
                                  })
                                });
                                
                                console.log(`AUTO ASSIGN: Response for task ${task.id}:`, response.status);
                                if (response.ok) {
                                  assignmentCount++;
                                  // Update local state
                                  setTasks(prev => prev.map(t => 
                                    t.id === task.id 
                                      ? { ...t, assigned_to: user.username, assigned_users: [user.username] }
                                      : t
                                  ));
                                } else {
                                  console.error(`Failed to assign task ${task.id}:`, response.status);
                                  const errorText = await response.text();
                                  console.error('Response body:', errorText);
                                }
                              } catch (error) {
                                console.error(`Error assigning task ${task.id}:`, error);
                              }
                            }
                          }
                          
                          // Refresh assignment data to show updated workloads
                          await refreshAssignmentData();
                          setSuccessMessage(`${assignmentCount} tasks auto-assigned successfully!`);
                        } catch (error) {
                          console.error('Auto-assignment failed:', error);
                          setError('Failed to auto-assign tasks. Please try again.');
                        } finally {
                          setLoading(false);
                        }
                      }}
                      variant="outlined"
                      size="small"
                    >
                      Auto Assign
                    </Button>
                  }
                />
                <CardContent>
                  <Box sx={{ maxHeight: 300, overflow: 'auto' }}>
                    {tasks.map(task => (
                      <Box key={task.id} sx={{ mb: 2, p: 2, bgcolor: 'grey.50', borderRadius: 1 }}>
                        <Box display="flex" justifyContent="between" alignItems="center" mb={1}>
                          <Typography variant="subtitle2" sx={{ flex: 1 }}>
                            {task.title}
                          </Typography>
                          <Chip 
                            label={task.data_type}
                            size="small"
                            color="primary"
                            variant="outlined"
                          />
                        </Box>
                        <Typography variant="body2" color="text.secondary" gutterBottom>
                          {task.task_types?.join(', ')} • {task.batch_count} samples
                        </Typography>
                        
                        <Box display="flex" gap={1} mb={1}>
                          <FormControl size="small" sx={{ minWidth: 120 }}>
                            <InputLabel>Assignment Type</InputLabel>
                            <Select
                              value={task.assignment_type || 'freelance'}
                              label="Assignment Type"
                              onChange={(e) => {
                                setTasks(prev => prev.map(t => 
                                  t.id === task.id 
                                    ? { ...t, assignment_type: e.target.value }
                                    : t
                                ));
                              }}
                            >
                              <MenuItem value="freelance">
                                <Box>
                                  <Typography variant="body2">Freelance</Typography>
                                  <Typography variant="caption" color="text.secondary">
                                    Can accept/reject
                                  </Typography>
                                </Box>
                              </MenuItem>
                              <MenuItem value="bound">
                                <Box>
                                  <Typography variant="body2">Bound</Typography>
                                  <Typography variant="caption" color="text.secondary">
                                    Must complete
                                  </Typography>
                                </Box>
                              </MenuItem>
                            </Select>
                          </FormControl>
                        </Box>
                        
                        <FormControl size="small" fullWidth sx={{ mt: 1 }}>
                          <InputLabel>Assign Users</InputLabel>
                          <Select
                            multiple
                            value={task.assigned_users || []}
                            label="Assign Users"
                            onChange={(e) => {
                              const selectedUsers = e.target.value as string[];
                              setTasks(prev => prev.map(t => 
                                t.id === task.id 
                                  ? { ...t, assigned_users: selectedUsers }
                                  : t
                              ));
                            }}
                            renderValue={(selected) => (
                              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                                {(selected as string[]).map((value) => {
                                  const user = (availableUsers || []).find((u: any) => u.username === value || u.id === value);
                                  return (
                                    <Chip 
                                      key={value} 
                                      label={user ? `${user.fname} ${user.lname}` : value}
                                      size="small"
                                    />
                                  );
                                })}
                              </Box>
                            )}
                          >
                            {(availableUsers || [])
                              .filter((u: any) => u?.role?.some?.((r: any) => ['annotator', 'validator', 'reviewer'].includes(r)))
                              .map((user: any) => {
                                const userWorkload = tasks.filter(t => 
                                  t.assigned_users?.includes(user.id) || t.assigned_users?.includes(user.username)
                                ).length;
                                
                                return (
                                  <MenuItem key={user.id} value={user.username}>
                                    <Checkbox 
                                      checked={(task.assigned_users || []).includes(user.username)}
                                    />
                                    <ListItemText 
                                      primary={`${user.fname} ${user.lname}`}
                                      secondary={`${(user.role || []).join(', ')} • ${userWorkload} tasks`}
                                    />
                                  </MenuItem>
                                );
                              })
                            }
                          </Select>
                        </FormControl>
                      </Box>
                    ))}
                  </Box>
                </CardContent>
              </Card>
              </Box>
            </Box>

            {/* Assignment Summary */}
            <Box>
              <Card>
                <CardHeader title="Assignment Summary" />
                <CardContent>
                  <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
                    <Box sx={{ flex: 1, minWidth: 200, textAlign: 'center' }}>
                      <Box textAlign="center">
                        <Typography variant="h4" color="primary">
                          {tasks.filter(t => t.assigned_users?.length > 0).length}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Tasks Assigned
                        </Typography>
                      </Box>
                    </Box>
                    <Box sx={{ flex: 1, minWidth: 200, textAlign: 'center' }}>
                      <Box textAlign="center">
                        <Typography variant="h4" color="warning.main">
                          {tasks.filter(t => !t.assigned_users?.length).length}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Unassigned Tasks
                        </Typography>
                      </Box>
                    </Box>
                    <Box sx={{ flex: 1, minWidth: 200, textAlign: 'center' }}>
                      <Box textAlign="center">
                        <Typography variant="h4" color="success.main">
                          {(availableUsers || []).filter((u: any) => u?.role?.some((r: any) => ['annotator', 'validator'].includes(r))).length}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Available Users
                        </Typography>
                      </Box>
                    </Box>
                    <Box sx={{ flex: 1, minWidth: 200, textAlign: 'center' }}>
                      <Box textAlign="center">
                        <Typography variant="h4" color="info.main">
                          {Math.round(tasks.reduce((acc, task) => acc + (task.assigned_users?.length || 0), 0) / 
                            Math.max((availableUsers || []).filter((u: any) => u?.role?.some((r: any) => ['annotator', 'validator'].includes(r))).length, 1))}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Avg Tasks/User
                        </Typography>
                      </Box>
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            </Box>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setAssignDialog(false)}>Cancel</Button>
          <Button 
            variant="contained" 
            onClick={async () => {
              try {
                console.log('MANUAL ASSIGN: Save button clicked');
                setLoading(true);
                const token = localStorage.getItem('token');
                console.log('MANUAL ASSIGN: Token:', token ? 'Found' : 'Missing');
                
                // Save task assignments using new API
                let assignmentCount = 0;
                console.log('MANUAL ASSIGN: Total tasks to check:', tasks.length);
                for (const task of tasks) {
                  if (task.assigned_users?.length > 0 && task.id) {
                    console.log(`MANUAL ASSIGN: Processing task ${task.id} with users:`, task.assigned_users);
                    
                    // Assign to each selected user
                    for (const userUsername of task.assigned_users) {
                      const user = availableUsers.find(u => u.username === userUsername);
                      if (user) {
                        try {
                          const response = await fetch(`${API_BASE_URL}/tasks/${task.id}/assign`, {
                            method: 'POST',
                            headers: {
                              'Content-Type': 'application/json',
                              'Authorization': `Bearer ${token}`
                            },
                            body: JSON.stringify({
                              user_id: user.id,
                              assignment_type: task.assignment_type || 'freelance',
                              deadline: null
                            })
                          });
                          
                          if (response.ok) {
                            assignmentCount++;
                          } else {
                            console.error(`Failed to assign task ${task.id} to ${userUsername}:`, response.status);
                          }
                        } catch (error) {
                          console.error(`Error assigning task ${task.id} to ${userUsername}:`, error);
                        }
                      }
                    }
                  }
                }
                
                console.log(`Successfully assigned ${assignmentCount} tasks`);
                
                setAssignDialog(false);
                setSuccessMessage('User assignments saved successfully!');
                await refreshAssignmentData(); // Refresh assignment stats immediately
                await loadDashboardData();
              } catch (error) {
                setError('Failed to save assignments. Please try again.');
              } finally {
                setLoading(false);
              }
            }}
            disabled={loading}
          >
            {loading ? <CircularProgress size={20} /> : 'Save Assignments'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Create User Account Dialog */}
      <Dialog open={createUserDialog} onClose={() => setCreateUserDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>Create User Account</DialogTitle>
        <DialogContent>
          <Alert severity="info" sx={{ mb: 2 }}>
            <Typography variant="body2">
              Create annotator or validator accounts to assign tasks and manage user access.
            </Typography>
          </Alert>
          <Stack spacing={3} sx={{ mt: 1 }}>
            <Stack direction="row" spacing={2}>
              <TextField
                label="First Name"
                fullWidth
                value={newUser.fname}
                onChange={(e) => setNewUser({ ...newUser, fname: e.target.value })}
                required
              />
              <TextField
                label="Last Name"
                fullWidth
                value={newUser.lname}
                onChange={(e) => setNewUser({ ...newUser, lname: e.target.value })}
                required
              />
            </Stack>
            <TextField
              label="Username"
              fullWidth
              value={newUser.username}
              onChange={(e) => setNewUser({ ...newUser, username: e.target.value })}
              required
            />
            <TextField
              label="Email"
              type="email"
              fullWidth
              value={newUser.email}
              onChange={(e) => setNewUser({ ...newUser, email: e.target.value })}
              required
            />
            <TextField
              label="Password"
              type="password"
              fullWidth
              value={newUser.password}
              onChange={(e) => setNewUser({ ...newUser, password: e.target.value })}
              required
            />
            <FormControl fullWidth>
              <InputLabel>Role</InputLabel>
              <Select
                multiple
                value={newUser.role}
                label="Role"
                onChange={(e) => setNewUser({ ...newUser, role: e.target.value as string[] })}
                renderValue={(selected) => (selected as string[]).join(', ')}
              >
                <MenuItem value="annotator">
                  <Checkbox checked={newUser.role.includes('annotator')} />
                  <ListItemText primary="Annotator" />
                </MenuItem>
                <MenuItem value="validator">
                  <Checkbox checked={newUser.role.includes('validator')} />
                  <ListItemText primary="Validator" />
                </MenuItem>
                <MenuItem value="reviewer">
                  <Checkbox checked={newUser.role.includes('reviewer')} />
                  <ListItemText primary="Reviewer" />
                </MenuItem>
              </Select>
            </FormControl>
            <TextField
              label="Skills (comma-separated)"
              fullWidth
              placeholder="e.g., text analysis, audio transcription, image labeling"
              helperText="Enter skills separated by commas"
            />
            <TextField
              label="Languages (comma-separated)"
              fullWidth
              value={newUser.languages.join(', ')}
              onChange={(e) => setNewUser({ ...newUser, languages: e.target.value.split(',').map(s => s.trim()) })}
              placeholder="e.g., en, es, fr"
              helperText="Enter language codes separated by commas"
            />
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setCreateUserDialog(false)}>Cancel</Button>
          <Button 
            variant="contained"
            onClick={handleCreateUser}
            disabled={loading || !newUser.username.trim() || !newUser.email.trim() || !newUser.password.trim() || !newUser.fname.trim() || !newUser.lname.trim()}
          >
            {loading ? <CircularProgress size={20} /> : 'Create Account'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Edit Project Dialog */}
      <Dialog open={editProjectDialog} onClose={() => setEditProjectDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>Edit Project</DialogTitle>
        <DialogContent>
          <Stack spacing={3} sx={{ mt: 1 }}>
            <TextField
              label="Project Title"
              fullWidth
              value={selectedProject?.title || ''}
              onChange={(e) => selectedProject && setSelectedProject({ ...selectedProject, title: e.target.value })}
            />
            <TextField
              label="Description"
              fullWidth
              multiline
              rows={3}
              value={selectedProject?.description || ''}
              onChange={(e) => selectedProject && setSelectedProject({ ...selectedProject, description: e.target.value })}
            />
            <TextField
              label="Guidelines"
              fullWidth
              multiline
              rows={3}
              value={selectedProject?.guidelines || ''}
              onChange={(e) => selectedProject && setSelectedProject({ ...selectedProject, guidelines: e.target.value })}
            />
            <TextField
              label="Requirements"
              fullWidth
              multiline
              rows={2}
              value={selectedProject?.requirements || ''}
              onChange={(e) => selectedProject && setSelectedProject({ ...selectedProject, requirements: e.target.value })}
            />
            <TextField
              label="Quality Threshold"
              type="number"
              inputProps={{ min: 0, max: 1, step: 0.1 }}
              value={selectedProject?.quality_threshold || 0.8}
              onChange={(e) => selectedProject && setSelectedProject({ ...selectedProject, quality_threshold: parseFloat(e.target.value) })}
            />
            <TextField
              label="Deadline"
              type="date"
              InputLabelProps={{ shrink: true }}
              value={selectedProject?.deadline ? selectedProject.deadline.split('T')[0] : ''}
              onChange={(e) => selectedProject && setSelectedProject({ ...selectedProject, deadline: e.target.value })}
            />
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setEditProjectDialog(false)}>Cancel</Button>
          <Button 
            onClick={handleEditProject} 
            variant="contained"
            disabled={!selectedProject?.title?.trim()}
          >
            Save Changes
          </Button>
        </DialogActions>
      </Dialog>

      {/* Delete Project Dialog */}
      <Dialog open={deleteProjectDialog} onClose={() => setDeleteProjectDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle color="error">Delete Project</DialogTitle>
        <DialogContent>
          <Alert severity="warning" sx={{ mb: 2 }}>
            This action cannot be undone. All tasks and data associated with this project will be permanently deleted.
          </Alert>
          <Stack spacing={2}>
            <Typography variant="body1">
              To confirm deletion, please type the project name exactly: <strong>{selectedProject?.title}</strong>
            </Typography>
            <TextField
              label="Project Name"
              fullWidth
              value={deleteConfirmation.projectName}
              onChange={(e) => setDeleteConfirmation(prev => ({ ...prev, projectName: e.target.value }))}
              placeholder="Type project name here"
            />
            <TextField
              label="Admin Password"
              type="password"
              fullWidth
              value={deleteConfirmation.adminPassword}
              onChange={(e) => setDeleteConfirmation(prev => ({ ...prev, adminPassword: e.target.value }))}
              placeholder="Enter your admin password"
            />
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDeleteProjectDialog(false)}>Cancel</Button>
          <Button 
            onClick={handleDeleteProject}
            color="error"
            variant="contained"
            disabled={
              deleteConfirmation.projectName !== (selectedProject?.title || selectedProject?.name) || 
              !deleteConfirmation.adminPassword.trim()
            }
          >
            Delete Project
          </Button>
        </DialogActions>
      </Dialog>

      {/* Task Details Dialog */}
      <Dialog open={taskDetailsDialog} onClose={() => setTaskDetailsDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>Task Details</DialogTitle>
        <DialogContent>
          {selectedTask && (
            <Stack spacing={2} sx={{ mt: 1 }}>
              <Box>
                <Typography variant="h6" color="primary">Basic Information</Typography>
                <Typography><strong>Task ID:</strong> {selectedTask.task_id || selectedTask.id}</Typography>
                <Typography><strong>Title:</strong> {selectedTask.title}</Typography>
                <Typography><strong>Description:</strong> {selectedTask.description || 'No description'}</Typography>
                <Typography><strong>Project ID:</strong> {selectedTask.project_id}</Typography>
              </Box>
              
              <Divider />
              
              <Box>
                <Typography variant="h6" color="primary">Task Configuration</Typography>
                <Typography><strong>Data Type:</strong> {selectedTask.data_type || 'N/A'}</Typography>
                <Typography><strong>Task Types:</strong> {selectedTask.task_types?.join(', ') || selectedTask.task_type || 'N/A'}</Typography>
                <Typography><strong>Priority:</strong> {selectedTask.priority || 'medium'}</Typography>
                <Typography><strong>Status:</strong> {selectedTask.status || 'created'}</Typography>
              </Box>
              
              <Divider />
              
              <Box>
                <Typography variant="h6" color="primary">Content & Files</Typography>
                <Typography><strong>Sample ID:</strong> {selectedTask.sample_id || 'N/A'}</Typography>
                <Typography><strong>File Path:</strong> {selectedTask.file_path || 'No files'}</Typography>
                <Typography><strong>Content:</strong> {selectedTask.content || 'No content provided'}</Typography>
              </Box>
              
              <Divider />
              
              <Box>
                <Typography variant="h6" color="primary">Quality Control</Typography>
                <Typography><strong>Gold Standard:</strong> {selectedTask.gold_standard ? 'Yes' : 'No'}</Typography>
                <Typography><strong>Requires Validation:</strong> {selectedTask.requires_validation ? 'Yes' : 'No'}</Typography>
              </Box>
              
              <Divider />
              
              <Box>
                <Typography variant="h6" color="primary">Assignment & Progress</Typography>
                <Typography><strong>Assigned To:</strong> {selectedTask.assigned_to || 'Unassigned'}</Typography>
                <Typography><strong>Created At:</strong> {selectedTask.created_at ? new Date(selectedTask.created_at).toLocaleString() : 'N/A'}</Typography>
                <Typography><strong>Updated At:</strong> {selectedTask.updated_at ? new Date(selectedTask.updated_at).toLocaleString() : 'N/A'}</Typography>
              </Box>
            </Stack>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setTaskDetailsDialog(false)}>Close</Button>
          <Button variant="contained" startIcon={<Edit />}>
            Edit Task
          </Button>
        </DialogActions>
      </Dialog>
    </DashboardLayout>
  );
};

export default AdminDashboard;
