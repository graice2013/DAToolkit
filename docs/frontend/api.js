/**
 * DataMind API Client
 */

const API_BASE = 'http://localhost:8000';

// Analysis Types Configuration
const ANALYSIS_TYPES = {
    // Original types
    trend: {
        name: '趋势分析',
        description: '分析数据随时间或类别的变化趋势',
        icon: '📈',
        config: ['x_axis', 'y_axis']
    },
    comparison: {
        name: '对比分析',
        description: '对比不同类别或组之间的差异',
        icon: '📊',
        config: ['group_axis', 'y_axis']
    },
    distribution: {
        name: '分布分析',
        description: '分析数值列的数据分布情况',
        icon: '📉',
        config: ['column']
    },
    correlation: {
        name: '相关性分析',
        description: '分析数值列之间的相关性',
        icon: '🔗',
        config: []
    },
    regression: {
        name: '回归分析',
        description: '建立变量间的回归模型',
        icon: '📐',
        config: ['x_axis', 'y_axis']
    },
    clustering: {
        name: '聚类分析',
        description: '将数据点分组为相似簇',
        icon: '🔍',
        config: ['features', 'n_clusters']
    },
    // Scikit-learn enhanced types
    sklearn_classification: {
        name: '分类模型 (sklearn)',
        description: '使用机器学习算法进行分类预测',
        icon: '🤖',
        config: ['target_column', 'feature_columns', 'algorithm', 'test_size'],
        algorithms: [
            { value: 'logistic_regression', name: '逻辑回归' },
            { value: 'svm', name: '支持向量机 (SVM)' },
            { value: 'random_forest', name: '随机森林' },
            { value: 'gradient_boosting', name: '梯度提升' },
            { value: 'knn', name: 'K近邻' },
            { value: 'naive_bayes', name: '朴素贝叶斯' },
            { value: 'decision_tree', name: '决策树' }
        ]
    },
    sklearn_regression: {
        name: '回归模型 (sklearn)',
        description: '使用机器学习算法进行回归预测',
        icon: '📏',
        config: ['target_column', 'feature_columns', 'algorithm', 'test_size'],
        algorithms: [
            { value: 'linear', name: '线性回归' },
            { value: 'ridge', name: '岭回归' },
            { value: 'lasso', name: 'Lasso回归' },
            { value: 'elastic_net', name: '弹性网络' },
            { value: 'svm', name: '支持向量回归 (SVR)' },
            { value: 'random_forest', name: '随机森林回归' },
            { value: 'gradient_boosting', name: '梯度提升回归' },
            { value: 'knn', name: 'K近邻回归' }
        ]
    },
    sklearn_clustering: {
        name: '聚类模型 (sklearn)',
        description: '使用高级聚类算法进行数据分组',
        icon: '🎯',
        config: ['feature_columns', 'algorithm', 'n_clusters'],
        algorithms: [
            { value: 'kmeans', name: 'K-Means' },
            { value: 'dbscan', name: 'DBSCAN' },
            { value: 'agglomerative', name: '层次聚类' },
            { value: 'mean_shift', name: 'Mean Shift' },
            { value: 'spectral', name: '谱聚类' },
            { value: 'gmm', name: '高斯混合模型' }
        ]
    },
    sklearn_dimensionality_reduction: {
        name: '降维分析 (sklearn)',
        description: '使用降维技术减少数据维度',
        icon: '🔽',
        config: ['feature_columns', 'algorithm', 'n_components'],
        algorithms: [
            { value: 'pca', name: '主成分分析 (PCA)' },
            { value: 'tsne', name: 't-SNE' },
            { value: 'svd', name: '奇异值分解 (SVD)' },
            { value: 'nmf', name: '非负矩阵分解 (NMF)' }
        ]
    },
    sklearn_model_selection: {
        name: '模型选择 (sklearn)',
        description: '使用网格搜索寻找最优超参数',
        icon: '⚙️',
        config: ['target_column', 'feature_columns', 'algorithm', 'task_type'],
        algorithms: [
            { value: 'random_forest', name: '随机森林' },
            { value: 'svm', name: '支持向量机' }
        ],
        taskTypes: [
            { value: 'classification', name: '分类' },
            { value: 'regression', name: '回归' }
        ]
    },
    statistical_test: {
        name: '统计检验',
        description: '检验组间差异是否具有统计学显著性（t检验、ANOVA、卡方等）',
        icon: '🔬',
        config: ['group_column', 'value_column', 'test', 'alpha'],
        algorithms: [
            { value: 'auto', name: '自动选择（推荐）' },
            { value: 'ttest_ind', name: '独立样本 t 检验' },
            { value: 'welch_ttest', name: 'Welch t 检验' },
            { value: 'anova', name: '单因素方差分析 (ANOVA)' },
            { value: 'mann_whitney_u', name: 'Mann-Whitney U 检验' },
            { value: 'kruskal_wallis', name: 'Kruskal-Wallis 检验' },
            { value: 'chi_square', name: '卡方检验' },
            { value: 'fisher_exact', name: 'Fisher 精确检验' }
        ]
    }
};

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
    },

    // Analysis Types Helper
    getAnalysisTypes() {
        return ANALYSIS_TYPES;
    },

    getAnalysisTypeConfig(type) {
        return ANALYSIS_TYPES[type] || null;
    }
};
