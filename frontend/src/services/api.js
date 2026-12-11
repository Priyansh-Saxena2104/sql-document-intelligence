import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
});

export const uploadDocument = async (formData) => {
  const response = await api.post('/documents/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const getDocuments = async (params = {}) => {
  const response = await api.get('/documents', { params });
  return response.data;
};

export const getDocument = async (id) => {
  const response = await api.get(`/documents/${id}`);
  return response.data;
};

export const submitQuery = async (data) => {
  const response = await api.post('/query', data);
  return response.data;
};

export const getQueries = async () => {
  const response = await api.get('/queries');
  return response.data;
};

export const getRetrieval = async (queryId) => {
  const response = await api.get(`/retrieval/${queryId}`);
  return response.data;
};

export const submitFeedback = async (data) => {
  const response = await api.post('/feedback', data);
  return response.data;
};

export const getAnalytics = async () => {
  const response = await api.get('/analytics');
  return response.data;
};

export const runEvaluation = async () => {
  const response = await api.get('/evaluation');
  return response.data;
};

export default api;
