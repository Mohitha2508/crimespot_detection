import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
});

export const getHealth = () => api.get('/health');
export const getCrimes = (params) => api.get('/crimes', { params });
export const createCrime = (data) => api.post('/crimes', data);
export const getHeatmap = (params) => api.get('/heatmap', { params });
export const getMonthlyTrends = (months = 12) => api.get('/analytics/trends/monthly', { params: { months } });
export const getYearlyTrends = () => api.get('/analytics/trends/yearly');
export const getCategories = () => api.get('/analytics/categories');
export const getAreas = () => api.get('/analytics/areas');
export const getAvailableCategories = () => api.get('/categories');
export const getAvailableAreas = () => api.get('/areas');
export const getTemporal = (patternType) => api.get(`/analytics/temporal/${patternType}`);
export const getDashboardSummary = () => api.get('/dashboard/summary');
export const getPredictions = () => api.get('/predictions');
export const trainModel = () => api.post('/predictions/train');
export const getModelMetrics = () => api.get('/predictions/metrics');
export const updateCrime = (incidentId, data) => api.patch(`/crimes/${incidentId}`, data);
export const deleteCrime = (incidentId) => api.delete(`/crimes/${incidentId}`);
export const exportCrimes = (params) => api.get('/export/crimes', { responseType: 'blob', params });

export default api;
