/**
 * DataMind API Client (v1)
 * 
 * 统一封装的 API 客户端，支持 v1 版本的所有接口
 * 自动处理认证令牌、错误处理和请求格式化
 */

const API_CONFIG = {
    BASE_URL: 'http://localhost:8000',
    VERSION: 'v1',
    TIMEOUT: 30000
};

/**
 * 构建完整 API URL
 * @param {string} endpoint - API 端点路径
 * @returns {string} 完整 URL
 */
function buildUrl(endpoint) {
    const prefix = `/api/${API_CONFIG.VERSION}`;
    return `${API_CONFIG.BASE_URL}${prefix}${endpoint}`;
}

/**
 * API 客户端类
 */
class ApiClient {
    constructor() {
        this.token = localStorage.getItem('accessToken') || null;
        this.refreshToken = localStorage.getItem('refreshToken') || null;
    }

    /**
     * 设置访问令牌
     * @param {string|null} token - 访问令牌
     */
    setToken(token) {
        this.token = token;
        if (token) {
            localStorage.setItem('accessToken', token);
        } else {
            localStorage.removeItem('accessToken');
        }
    }

    /**
     * 设置刷新令牌
     * @param {string|null} token - 刷新令牌
     */
    setRefreshToken(token) {
        this.refreshToken = token;
        if (token) {
            localStorage.setItem('refreshToken', token);
        } else {
            localStorage.removeItem('refreshToken');
        }
    }

    /**
     * 清除所有令牌
     */
    clearTokens() {
        this.token = null;
        this.refreshToken = null;
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
    }

    /**
     * 发送 HTTP 请求
     * @param {string} endpoint - API 端点
     * @param {Object} options - 请求选项
     * @returns {Promise<Object>} 响应数据
     */
    async request(endpoint, options = {}) {
        const url = buildUrl(endpoint);
        
        const headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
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
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), API_CONFIG.TIMEOUT);
            
            config.signal = controller.signal;
            const response = await fetch(url, config);
            clearTimeout(timeoutId);

            const data = await response.json();

            if (!response.ok) {
                // 处理 401 未授权错误，尝试刷新令牌
                if (response.status === 401 && this.refreshToken && endpoint !== '/auth/refresh') {
                    const refreshed = await this.auth.refresh(this.refreshToken);
                    if (refreshed?.data?.access_token) {
                        this.setToken(refreshed.data.access_token);
                        // 重试原请求
                        return this.request(endpoint, options);
                    }
                }
                throw new Error(data.message || data.detail || '请求失败');
            }

            return data;
        } catch (error) {
            if (error.name === 'AbortError') {
                throw new Error('请求超时');
            }
            console.error('API Error:', error);
            throw error;
        }
    }

    // HTTP 方法快捷方式
    async get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    }

    async post(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    async put(endpoint, data) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    async delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }

    /**
     * 上传文件
     * @param {string} endpoint - API 端点
     * @param {FormData} formData - 表单数据
     * @returns {Promise<Object>} 响应数据
     */
    async upload(endpoint, formData) {
        const url = buildUrl(endpoint);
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
                throw new Error(data.message || data.detail || '上传失败');
            }

            return data;
        } catch (error) {
            console.error('Upload Error:', error);
            throw error;
        }
    }

    // ==================== 认证模块 ====================
    auth = {
        register: (data) => this.post('/auth/register', data),
        login: (data) => this.post('/auth/login', data),
        refresh: (token) => this.post('/auth/refresh', { refresh_token: token }),
        me: () => this.get('/auth/me'),
        logout: () => {
            this.clearTokens();
            return Promise.resolve({ success: true });
        }
    };

    // ==================== 项目管理 ====================
    projects = {
        list: (params = {}) => {
            const query = new URLSearchParams(params).toString();
            return this.get(`/projects${query ? '?' + query : ''}`);
        },
        get: (id) => this.get(`/projects/${id}`),
        create: (data) => this.post('/projects', data),
        update: (id, data) => this.put(`/projects/${id}`, data),
        delete: (id) => this.delete(`/projects/${id}`)
    };

    // ==================== 数据集管理 ====================
    datasets = {
        list: (projectId, params = {}) => {
            const query = new URLSearchParams({ project_id: projectId, ...params }).toString();
            return this.get(`/datasets?${query}`);
        },
        get: (id) => this.get(`/datasets/${id}`),
        upload: (file, projectId, name, description) => {
            const formData = new FormData();
            formData.append('file', file);
            formData.append('project_id', projectId);
            if (name) formData.append('name', name);
            if (description) formData.append('description', description);
            return this.upload('/datasets/upload', formData);
        },
        update: (id, data) => this.put(`/datasets/${id}`, data),
        delete: (id) => this.delete(`/datasets/${id}`),
        preview: (id, limit = 100) => this.get(`/datasets/${id}/preview?limit=${limit}`)
    };

    // ==================== 数据分析 ====================
    analysis = {
        list: (projectId, params = {}) => {
            const query = new URLSearchParams({ project_id: projectId, ...params }).toString();
            return this.get(`/analysis?${query}`);
        },
        get: (id) => this.get(`/analysis/${id}`),
        create: (data) => this.post('/analysis', data),
        update: (id, data) => this.put(`/analysis/${id}`, data),
        delete: (id) => this.delete(`/analysis/${id}`),
        execute: (id) => this.post(`/analysis/${id}/execute`, {}),
        exportChart: (id, format = 'png') => this.get(`/analysis/${id}/chart?format=${format}`)
    };

    // ==================== AI 对话 ====================
    chat = {
        listConversations: (params = {}) => {
            const query = new URLSearchParams(params).toString();
            return this.get(`/chat/conversations${query ? '?' + query : ''}`);
        },
        getConversation: (id, params = {}) => {
            const query = new URLSearchParams(params).toString();
            return this.get(`/chat/conversations/${id}${query ? '?' + query : ''}`);
        },
        createConversation: (data) => this.post('/chat/conversations', data),
        sendMessage: (data) => this.post('/chat/messages', data),
        deleteConversation: (id) => this.delete(`/chat/conversations/${id}`)
    };

    // ==================== 报告管理 ====================
    reports = {
        listTemplates: () => this.get('/reports/templates'),
        list: (params = {}) => {
            const query = new URLSearchParams(params).toString();
            return this.get(`/reports${query ? '?' + query : ''}`);
        },
        get: (id) => this.get(`/reports/${id}`),
        generate: (data) => this.post('/reports/generate', data),
        preview: (id) => this.get(`/reports/${id}/preview`),
        export: (id, format = 'pdf') => this.get(`/reports/${id}/export?format=${format}`),
        share: (id, expiresHours = 24) => this.post(`/reports/${id}/share`, { expires_hours: expiresHours }),
        delete: (id) => this.delete(`/reports/${id}`)
    };

    // ==================== 图表生成 ====================
    charts = {
        listTypes: () => this.get('/charts/types'),
        generate: (data) => this.post('/charts/generate', data)
    };

    // ==================== 系统管理 ====================
    system = {
        health: () => this.get('/system/health'),
        info: () => this.get('/system/info'),
        status: () => this.get('/system/status')
    };
}

// 创建全局 API 客户端实例
const apiClient = new ApiClient();

// 导出供全局使用
window.ApiClient = apiClient;
window.apiClient = apiClient;
