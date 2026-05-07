/**
 * DataMind API Client
 */

const API_BASE = 'http://localhost:8000';

const ApiClient = {
    token: localStorage.getItem('accessToken') || null,

    setToken(token) {
        this.token = token;
        if (token) {
            localStorage.setItem('accessToken', token);
        } else {
            localStorage.removeItem('accessToken');
        }
    },

    async request(endpoint, options = {}) {
        const url = `${API_BASE}${endpoint}`;

        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        const config = {
            ...options,
            headers
        };

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Request failed');
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },

    async get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    },

    async post(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },

    async put(endpoint, data) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    },

    async delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    },

    async upload(endpoint, formData) {
        const url = `${API_BASE}${endpoint}`;
        const headers = {};

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        try {
            const response = await fetch(url, {
                method: 'POST',
                headers,
                body: formData
            });
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Upload failed');
            }

            return data;
        } catch (error) {
            console.error('Upload Error:', error);
            throw error;
        }
    },

    auth: {
        async register(data) {
            return ApiClient.post('/auth/register', data);
        },

        async login(data) {
            return ApiClient.post('/auth/login', data);
        },

        async refresh(token) {
            return ApiClient.post('/auth/refresh', { refresh_token: token });
        },

        async me() {
            return ApiClient.get('/auth/me');
        }
    },

    projects: {
        async list() {
            return ApiClient.get('/projects');
        },

        async get(projectId) {
            return ApiClient.get(`/projects/${projectId}`);
        },

        async create(data) {
            return ApiClient.post('/projects', data);
        },

        async update(projectId, data) {
            return ApiClient.put(`/projects/${projectId}`, data);
        },

        async delete(projectId) {
            return ApiClient.delete(`/projects/${projectId}`);
        }
    },

    datasets: {
        async list(projectId) {
            return ApiClient.get(`/datasets?project_id=${projectId}`);
        },

        async get(datasetId) {
            return ApiClient.get(`/datasets/${datasetId}`);
        },

        async upload(file, projectId, name, description) {
            const formData = new FormData();
            formData.append('file', file);
            formData.append('project_id', projectId);
            if (name) formData.append('name', name);
            if (description) formData.append('description', description);

            return ApiClient.upload('/datasets/upload', formData);
        },

        async update(datasetId, data) {
            return ApiClient.put(`/datasets/${datasetId}`, data);
        },

        async delete(datasetId) {
            return ApiClient.delete(`/datasets/${datasetId}`);
        },

        async preview(datasetId, limit = 100) {
            return ApiClient.get(`/datasets/${datasetId}/preview?limit=${limit}`);
        }
    },

    analysis: {
        async list(projectId) {
            return ApiClient.get(`/analysis?project_id=${projectId}`);
        },

        async get(analysisId) {
            return ApiClient.get(`/analysis/${analysisId}`);
        },

        async create(data) {
            return ApiClient.post('/analysis', data);
        },

        async execute(analysisId) {
            return ApiClient.post(`/analysis/${analysisId}/execute`, {});
        },

        async update(analysisId, data) {
            return ApiClient.put(`/analysis/${analysisId}`, data);
        },

        async delete(analysisId) {
            return ApiClient.delete(`/analysis/${analysisId}`);
        }
    },

    chat: {
        async listConversations() {
            return ApiClient.get('/chat/conversations');
        },

        async getConversation(conversationId) {
            return ApiClient.get(`/chat/conversations/${conversationId}`);
        },

        async createConversation(data) {
            return ApiClient.post('/chat/conversations', data);
        },

        async sendMessage(data) {
            return ApiClient.post('/chat/messages', data);
        },

        async deleteConversation(conversationId) {
            return ApiClient.delete(`/chat/conversations/${conversationId}`);
        }
    }
};
