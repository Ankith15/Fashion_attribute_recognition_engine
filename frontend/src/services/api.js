import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
});

export const api = {
  /**
   * Endpoint 1: Analyze a single image
   * POST /api/v1/Analyze
   */
  analyzeImage: async (file, customFeaturesInput = '') => {
    const formData = new FormData();
    formData.append('file', file);
    if (customFeaturesInput) {
      formData.append('custom_features_input', customFeaturesInput);
    }
    
    const response = await apiClient.post('/Analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  /**
   * Endpoint 2: Bulk analyze zip file
   * POST /api/v1/bulk-analyze
   */
  bulkAnalyze: async (file, collectionName, customFeaturesInput = '', customFeaturesFile = null) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('collection_name', collectionName);
    
    if (customFeaturesInput) {
      formData.append('custom_features_input', customFeaturesInput);
    }
    if (customFeaturesFile) {
      formData.append('custom_features_file', customFeaturesFile);
    }

    const response = await apiClient.post('/bulk-analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  /**
   * Endpoint 3: Check job status
   * GET /api/v1/bulk-analyze/status/{job_id}
   */
  switchJobStatus: async (jobId) => {
    const response = await apiClient.get(`/bulk-analyze/status/${jobId}`);
    return response.data;
  },

  /**
   * Endpoint 4: Download Collection CSV
   * GET /api/v1/collection/{collection_name}/download
   */
  downloadCollectionCSV: (collectionName) => {
    // We can just open this in a new tab or trigger a download via link since it's a streaming GET response
    window.open(`${API_BASE_URL}/collection/${collectionName}/download`, '_blank');
  }
};
