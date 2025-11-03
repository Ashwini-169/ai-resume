import axios from 'axios';
import toast from 'react-hot-toast';

// Create axios instance with default configuration
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle common errors
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    const { response } = error;

    if (response) {
      const { status, data } = response;

      switch (status) {
        case 401:
          // Unauthorized - token expired or invalid
          localStorage.removeItem('auth_token');
          localStorage.removeItem('user');
          window.location.href = '/auth/login';
          toast.error('Your session has expired. Please log in again.');
          break;

        case 403:
          // Forbidden - insufficient permissions
          toast.error('You do not have permission to perform this action.');
          break;

        case 404:
          // Not found
          toast.error(data?.detail || 'The requested resource was not found.');
          break;

        case 422:
          // Validation error
          if (data?.detail && Array.isArray(data.detail)) {
            data.detail.forEach((err) => {
              toast.error(`${err.loc?.join('.')}: ${err.msg}`);
            });
          } else {
            toast.error(data?.detail || 'Validation error occurred.');
          }
          break;

        case 429:
          // Rate limit exceeded
          toast.error('Too many requests. Please try again later.');
          break;

        case 500:
          // Internal server error
          toast.error('An internal server error occurred. Please try again.');
          break;

        default:
          toast.error(data?.detail || 'An error occurred. Please try again.');
      }
    } else if (error.code === 'ECONNABORTED') {
      toast.error('Request timed out. Please check your connection and try again.');
    } else if (error.message === 'Network Error') {
      toast.error('Network error. Please check your connection and try again.');
    } else {
      toast.error('An unexpected error occurred.');
    }

    return Promise.reject(error);
  }
);

// API service methods
export const apiService = {
  // Auth endpoints
  auth: {
    login: async (credentials) => {
      const response = await api.post('/api/auth/login', credentials);
      return response.data;
    },

    register: async (userData) => {
      const response = await api.post('/api/auth/register', userData);
      return response.data;
    },

    refreshToken: async () => {
      const response = await api.post('/api/auth/refresh');
      return response.data;
    },

    logout: async () => {
      const response = await api.post('/api/auth/logout');
      return response.data;
    },

    getCurrentUser: async () => {
      const response = await api.get('/api/auth/me');
      return response.data;
    },
  },

  // Resume endpoints
  resume: {
    upload: async (formData) => {
      const response = await api.post('/api/resume/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return response.data;
    },

    getMasterResume: async (userId) => {
      const response = await api.get(`/api/resume/master/${userId}`);
      return response.data;
    },

    getResumeHistory: async (userId) => {
      const response = await api.get(`/api/resume/history/${userId}`);
      return response.data;
    },

    updateMasterResume: async (userId, resumeData) => {
      const response = await api.put(`/api/resume/master/${userId}`, resumeData);
      return response.data;
    },

    generateTailoredResume: async (data) => {
      const response = await api.post('/api/tailor/generate', data);
      return response.data;
    },

    getTailoredResume: async (tailoredId) => {
      const response = await api.get(`/api/tailor/tailored/${tailoredId}`);
      return response.data;
    },

    getUserTailoredResumes: async (userId) => {
      const response = await api.get(`/api/tailor/user/${userId}`);
      return response.data;
    },
  },

  // Job description endpoints
  jobDescription: {
    analyze: async (jdData) => {
      const response = await api.post('/api/jd/analyze', jdData);
      return response.data;
    },

    getJobDescription: async (jdId) => {
      const response = await api.get(`/api/jd/${jdId}`);
      return response.data;
    },

    getUserJobDescriptions: async (userId) => {
      const response = await api.get(`/api/jd/user/${userId}`);
      return response.data;
    },

    deleteJobDescription: async (jdId) => {
      const response = await api.delete(`/api/jd/${jdId}`);
      return response.data;
    },
  },

  // Skill gap analysis endpoints
  skillGap: {
    analyzeGap: async (params) => {
      const response = await api.get('/api/gap/analysis', { params });
      return response.data;
    },

    getGapSummary: async (userId, limit = 10) => {
      const response = await api.get(`/api/gap/summary/${userId}`, {
        params: { limit }
      });
      return response.data;
    },

    getImprovementRecommendations: async (userId, jdId, priorityOnly = false) => {
      const response = await api.get(`/api/gap/recommendations/${userId}`, {
        params: { jd_id: jdId, priority_only: priorityOnly }
      });
      return response.data;
    },

    compareMultipleJDs: async (userId, jdIds) => {
      const response = await api.post('/api/gap/compare-multiple', {
        user_id: userId,
        jd_ids: jdIds
      });
      return response.data;
    },
  },

  // ATS scoring endpoints
  ats: {
    calculateScore: async (params) => {
      const response = await api.get('/api/ats/score', { params });
      return response.data;
    },

    getOptimizationSuggestions: async (params) => {
      const response = await api.get('/api/ats/suggestions', { params });
      return response.data;
    },

    compareATSScores: async (params) => {
      const response = await api.get('/api/ats/compare', { params });
      return response.data;
    },
  },

  // Health check
  health: async () => {
    const response = await api.get('/health');
    return response.data;
  },
};

// Upskilling service (separate base URL)
const upskillingApi = axios.create({
  baseURL: process.env.REACT_APP_UPSKILLING_URL || 'http://localhost:5001',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const upskillingService = {
  // Courses endpoints
  courses: {
    searchCourses: async (params) => {
      const response = await upskillingApi.get('/api/courses/search', { params });
      return response.data;
    },

    getPopularCourses: async (params) => {
      const response = await upskillingApi.get('/api/courses/popular', { params });
      return response.data;
    },

    getAvailableSkills: async () => {
      const response = await upskillingApi.get('/api/courses/skills');
      return response.data;
    },

    getPlatforms: async () => {
      const response = await upskillingApi.get('/api/courses/platforms');
      return response.data;
    },

    recommendCourses: async (data) => {
      const response = await upskillingApi.post('/api/courses/recommend', data);
      return response.data;
    },
  },

  // Learning path endpoints
  learningPath: {
    generatePath: async (data) => {
      const response = await upskillingApi.post('/api/learning-path/generate', data);
      return response.data;
    },

    getUserPath: async (userId) => {
      const response = await upskillingApi.get(`/api/learning-path/user/${userId}`);
      return response.data;
    },

    updateProgress: async (userId, data) => {
      const response = await upskillingApi.put(`/api/learning-path/progress/${userId}`, data);
      return response.data;
    },

    estimateTime: async (data) => {
      const response = await upskillingApi.post('/api/learning-path/estimate', data);
      return response.data;
    },
  },

  // Trends endpoints
  trends: {
    getTrendingSkills: async (params) => {
      const response = await upskillingApi.get('/api/trends/skills', { params });
      return response.data;
    },

    getAdjacentSkills: async (params) => {
      const response = await upskillingApi.get('/api/trends/adjacent', { params });
      return response.data;
    },

    compareTrends: async (data) => {
      const response = await upskillingApi.post('/api/trends/compare', data);
      return response.data;
    },

    getMarketAnalysis: async (data) => {
      const response = await upskillingApi.post('/api/trends/market-analysis', data);
      return response.data;
    },
  },

  // Projects endpoints
  projects: {
    getSuggestions: async (params) => {
      const response = await upskillingApi.get('/api/projects/suggestions', { params });
      return response.data;
    },

    getMultiSkillProjects: async (data) => {
      const response = await upskillingApi.post('/api/projects/multi-skill', data);
      return response.data;
    },

    generateLearningPathProjects: async (data) => {
      const response = await upskillingApi.post('/api/projects/learning-path', data);
      return response.data;
    },

    buildPortfolioProjects: async (data) => {
      const response = await upskillingApi.post('/api/projects/portfolio-builder', data);
      return response.data;
    },
  },

  // Health check
  health: async () => {
    const response = await upskillingApi.get('/health');
    return response.data;
  },
};

export default api;