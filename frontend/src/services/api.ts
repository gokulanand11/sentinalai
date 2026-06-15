import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('sentinel_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('sentinel_token');
      localStorage.removeItem('sentinel_user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  register: (data: { name: string; email: string; password: string; role?: string }) =>
    api.post('/auth/register', data),
  me: (email: string) => api.get('/auth/me', { params: { email } }),
};

export const logsAPI = {
  upload: (file: File) => {
    const form = new FormData();
    form.append('file', file);
    return api.post('/logs/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  list: (params?: { limit?: number; offset?: number }) =>
    api.get('/logs/list', { params }),
  search: (params: { q: string; fileType?: string; limit?: number; offset?: number }) =>
    api.get('/logs/search', { params }),
  get: (id: string) => api.get(`/logs/${id}`),
  delete: (id: string) => api.delete(`/logs/${id}`),
};

export const incidentsAPI = {
  list: (params?: { severity?: string; minRisk?: number; limit?: number; offset?: number }) =>
    api.get('/incidents/list', { params }),
  stats: () => api.get('/incidents/stats'),
  get: (id: string) => api.get(`/incidents/${id}`),
  updateStatus: (id: string, status: string) =>
    api.patch(`/incidents/${id}/status?status=${status}`),
};

export const aiAPI = {
  analyze: (logContent: string, context?: string) =>
    api.post('/ai/analyze', { log_content: logContent, context }),
  analyzeById: (logId: string) => api.post(`/ai/analyze/${logId}`),
  chat: (message: string, logId?: string, history?: { role: string; content: string }[]) =>
    api.post('/ai/chat', { message, log_id: logId, conversation_history: history }),
  threats: (logId: string) => api.get(`/ai/threats/${logId}`),
};

export const reportsAPI = {
  generate: (data: { incidentIds: string[]; title: string }) =>
    api.post('/reports/generate', data),
  get: (id: string) => api.get(`/reports/${id}`),
  export: (id: string, format = 'json') =>
    api.get(`/reports/export/${id}?format=${format}`),
};

export const dashboardAPI = {
  stats: () => api.get('/api/stats/dashboard'),
};
