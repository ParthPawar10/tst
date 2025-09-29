import axios, { AxiosInstance } from 'axios';
import { User, RegisterData } from '../types';

export interface AuthToken {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export const api: AxiosInstance = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8001/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const apiV2: AxiosInstance = axios.create({
  baseURL: process.env.REACT_APP_API_URL_V2 || 'http://localhost:8001/api/v2',
  headers: {
    'Content-Type': 'application/json',
  },
});

const addAuthInterceptor = (apiInstance: AxiosInstance): void => {
  apiInstance.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem('token');
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error) => Promise.reject(error)
  );

  apiInstance.interceptors.response.use(
    (response) => response,
    (error) => {
      if (error.response?.status === 401) {
        localStorage.removeItem('token');
        window.location.href = '/login';
      }
      return Promise.reject(error);
    }
  );
};

addAuthInterceptor(api);
addAuthInterceptor(apiV2);

export const setAuthToken = (token: string): void => {
  localStorage.setItem('token', token);
  api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  apiV2.defaults.headers.common['Authorization'] = `Bearer ${token}`;
};

export const removeAuthToken = (): void => {
  localStorage.removeItem('token');
  delete api.defaults.headers.common['Authorization'];
  delete apiV2.defaults.headers.common['Authorization'];
};

const token = localStorage.getItem('token');
if (token) {
  setAuthToken(token);
}

export const authAPI = {
  login: async (username: string, password: string): Promise<AuthToken> => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    
    const response = await api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },

  register: async (userData: RegisterData): Promise<AuthToken> => {
    const response = await api.post('/auth/register', userData);
    return response.data;
  },

  getMe: async (): Promise<User> => {
    const response = await api.get('/auth/me');
    return response.data.user;
  },
};

export const projectAPI = {
  getProjects: async () => {
    const response = await api.get('/projects/');
    return response.data;
  },

  getProject: async (projectId: string) => {
    const response = await api.get(`/projects/${projectId}`);
    return response.data;
  },

  createProject: async (projectData: any) => {
    const response = await api.post('/projects/', projectData);
    return response.data;
  },

  updateProject: async (projectId: string, projectData: any) => {
    const response = await api.put(`/projects/${projectId}`, projectData);
    return response.data;
  },

  deleteProject: async (projectId: string) => {
    const response = await api.delete(`/projects/${projectId}`);
    return response.data;
  },
};

export const llmAPI = {
  createLLMAnnotation: async (annotationData: any) => {
    const response = await apiV2.post('/llm/annotations/', annotationData);
    return response.data;
  },

  getLLMAnnotations: async (taskId: string) => {
    const response = await apiV2.get(`/llm/annotations/task/${taskId}`);
    return response.data;
  },
};

export default api;
