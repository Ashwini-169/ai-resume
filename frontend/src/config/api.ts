/**
 * API Configuration for Frontend
 */

export const API_CONFIG = {
  baseURL: process.env.REACT_APP_API_URL || 'http://127.0.0.1:8080',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
};

export const API_ENDPOINTS = {
  // Auth endpoints
  register: '/api/auth/register',
  login: '/api/auth/login',
  
  // Resume endpoints
  uploadResume: '/api/resume/upload',
  getMasterResume: (userId: number) => `/api/resume/master/${userId}`,
  getResumeHistory: (userId: number) => `/api/resume/history/${userId}`,
  updateMasterResume: (userId: number) => `/api/resume/master/${userId}`,
  
  // Job Description endpoints
  analyzeJD: '/api/jd/analyze',
  
  // Gap Analysis endpoints
  analyzeGap: '/api/gap/analyze',
  
  // Resume Tailoring endpoints
  tailorResume: '/api/tailor/generate',
  
  // ATS Scoring endpoints
  scoreATS: '/api/ats/score',
};

// API helper functions
export const getAuthToken = (): string | null => {
  return localStorage.getItem('access_token');
};

export const setAuthToken = (token: string): void => {
  localStorage.setItem('access_token', token);
};

export const removeAuthToken = (): void => {
  localStorage.removeItem('access_token');
};

export const getAuthHeaders = (): Record<string, string> => {
  const token = getAuthToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
};