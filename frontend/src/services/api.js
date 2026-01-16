import axios from 'axios';

const API_URL = 'http://127.0.0.1:5001/api';

// Helper to get JWT token from local storage (consistent with AuthContext)
const getAuthHeader = () => {
    const token = localStorage.getItem('token');
    if (token) {
        return { Authorization: `Bearer ${token}` };
    }
    return {};
};

// Response validation utility
const validateApiResponse = (response, expectedFields = []) => {
    if (!response || typeof response !== 'object') {
        throw new Error('Invalid API response format');
    }

    if (expectedFields.length > 0) {
        const missingFields = expectedFields.filter(field => !(field in response));
        if (missingFields.length > 0) {
            throw new Error(`API response missing required fields: ${missingFields.join(', ')}`);
        }
    }

    return response;
};

export const scanAPI = {
    login: async (username, password) => {
        try {
            const response = await axios.post(`${API_URL.replace('/api', '/auth')}/login`, { username, password });
            return validateApiResponse(response.data, ['access_token']);
        } catch (error) {
            throw new Error(`Login failed: ${error.message}`);
        }
    },
    getLogs: async () => {
        try {
            const response = await axios.get(`${API_URL}/logs`, { headers: getAuthHeader() });
            return validateApiResponse(response.data, ['id', 'scan_type', 'target']); // Array of logs expected
        } catch (error) {
            throw new Error(`Failed to fetch logs: ${error.message}`);
        }
    },
    runNetworkScan: async (target) => {
        return axios.post(`${API_URL}/scan`, { target }, { headers: getAuthHeader() });
    },
    runCodeAudit: async (auditData) => {
        try {
            const response = await axios.post(`${API_URL}/audit`, auditData, { headers: getAuthHeader() });
            return response.data; // Return full response for advanced scanning results
        } catch (error) {
            throw new Error(`Code audit failed: ${error.response?.data?.error || error.message}`);
        }
    },
    runAttack: async (url, vectors, permission_confirmed) => {
        return axios.post(`${API_URL}/attack`, { url, vectors, permission_confirmed }, { headers: getAuthHeader() });
    },
    clearLogs: async () => {
        return axios.delete(`${API_URL}/logs`, { headers: getAuthHeader() });
    },
    runAIAnalysis: async () => {
        try {
            const response = await axios.post(`${API_URL}/analyze/logs`, {}, { headers: getAuthHeader() });
            return validateApiResponse(response.data, ['summary']); // At least summary expected
        } catch (error) {
            throw new Error(`AI Analysis failed: ${error.message}`);
        }
    }
};