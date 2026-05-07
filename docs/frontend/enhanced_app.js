/**
 * DataMind - 增强版应用入口
 * 包含完整的登录注册功能
 */

// 全局状态管理
const AppState = {
    currentPage: 'welcome',
    currentUser: null,
    projects: [],
    datasets: [],
    analyses: [],
    reports: [],
    selectedProject: null,
    selectedDataset: null,
    selectedAnalysis: null,
    chatHistory: [],
    currentConversationId: null,
    charts: {},
    isAuthenticated: false
};

// 工具函数
const Utils = {
    formatNumber(num) {
        return num.toLocaleString('zh-CN');
    },
    formatFileSize(bytes) {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
        return (bytes / 1024 / 1024).toFixed(1) + ' MB';
    },
    getCurrentTime() {
        return new Date().toLocaleString('zh-CN', {
            year: 'numeric', month: '2-digit', day: '2-digit',
            hour: '2-digit', minute: '2-digit'
        });
    },
    generateId() {
        return 'id_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }
};

// 页面导航
const Navigation = {
    showPage(pageName) {
        const pages = ['welcome', 'login', 'register', 'import', 'analysis', 'visualization', 'report', 'assistant'];
        const titles = {
            'welcome': '首页', 'login': '登录', 'register': '注册',
            'import': '数据导入', 'analysis': '数据分析', 'visualization': '数据可视化',
            'report': '报告生成', 'assistant': 'AI智能助手'
        };

        AppState.currentPage = pageName;

        pages.forEach(page => {
            const pageEl = document.getElementById(page + 'Page');
            if (pageEl) pageEl.style.display = 'none';
        });

        const pageEl = document.getElementById(pageName + 'Page');
        if (pageEl) pageEl.style.display = pageName === 'welcome' ? 'flex' : 'block';

        const titleEl = document.getElementById('pageTitle');
        if (titleEl) titleEl.textContent = titles[pageName];

        const breadcrumbEl = document.getElementById('breadcrumb');
        if (breadcrumbEl) breadcrumbEl.innerHTML = `<span class="breadcrumb-item">${titles[pageName]}</span>`;

        document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));

        const activeNavItem = Array.from(document.querySelectorAll('.nav-item')).find(item => {
            return item.textContent.includes(titles[pageName]);
        });

        if (activeNavItem) activeNavItem.classList.add('active');

        if (pageName === 'visualization') {
            setTimeout(() => Charts.initMainChart, 100);
        }
        if (pageName === 'welcome' && AppState.isAuthenticated) {
            DataManager.loadDashboard();
        }
    }
};

// 图表管理
const Charts = {
    mainChart: null,
    analysisChart: null,
    currentType: 'bar',
    getChartOption(type) {
        const baseOption = {
            tooltip: { trigger: 'axis' },
            legend: { data: ['华东区', '华北区', '华南区'] },
            grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
            xAxis: { type: 'category', data: ['1月', '2月', '3月', '4月', '5月', '6月'] },
            yAxis: { type: 'value' }
        };

        switch (type) {
            case 'bar':
                return {
                    ...baseOption,
                    series: [
                        { name: '华东区', type: 'bar', data: [120000, 145000, 168000, 155000, 189000, 210000], itemStyle: { color: '#4F46E5' } },
                        { name: '华北区', type: 'bar', data: [90000, 105000, 120000, 110000, 130000, 145000], itemStyle: { color: '#10B981' } },
                        { name: '华南区', type: 'bar', data: [110000, 130000, 150000, 140000, 160000, 175000], itemStyle: { color: '#F59E0B' } }
                    ]
                };
            case 'line':
                return {
                    ...baseOption,
                    series: [
                        { name: '华东区', type: 'line', smooth: true, data: [120000, 145000, 168000, 155000, 189000, 210000], itemStyle: { color: '#4F46E5' } },
                        { name: '华北区', type: 'line', smooth: true, data: [90000, 105000, 120000, 110000, 130000, 145000], itemStyle: { color: '#10B981' } }
                    ]
                };
            case 'pie':
                return {
                    tooltip: { trigger: 'item', formatter: '{a} <br/>{b}: {c} ({d}%)' },
                    legend: { orient: 'vertical', left: 'left', data: ['华东区', '华北区', '华南区', '西南区', '西北区'] },
                    series: [{
                        type: 'pie',
                        radius: ['40%', '70%'],
                        avoidLabelOverlap: false,
                        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
                        data: [
                            { value: 580000, name: '华东区', itemStyle: { color: '#4F46E5' } },
                            { value: 450000, name: '华北区', itemStyle: { color: '#10B981' } },
                            { value: 480000, name: '华南区', itemStyle: { color: '#F59E0B' } },
                            { value: 320000, name: '西南区', itemStyle: { color: '#EF4444' } },
                            { value: 210000, name: '西北区', itemStyle: { color: '#8B5CF6' } }
                        ]
                    }]
                };
            default:
                return baseOption;
        }
    },
    initMainChart() {
        const chartDom = document.getElementById('mainChart');
        if (!chartDom) return;
        if (this.mainChart) this.mainChart.dispose();
        this.mainChart = echarts.init(chartDom);
        const option = this.getChartOption(this.currentType);
        this.mainChart.setOption(option);
    },
    changeType(type) {
        this.currentType = type;
        document.querySelectorAll('.chart-type-btn').forEach(btn => btn.classList.remove('active'));
        event.target.closest('.chart-type-btn').classList.add('active');
        this.initMainChart();
    },
    initAnalysisChart() {
        const chartDom = document.getElementById('analysisChart');
        if (!chartDom) return;
        if (this.analysisChart) this.analysisChart.dispose();
        this.analysisChart = echarts.init(chartDom);
        const option = {
            tooltip: { trigger: 'axis' },
            legend: { data: ['销售额', '目标'] },
            xAxis: { type: 'category', data: ['1月', '2月', '3月', '4月', '5月', '6月'] },
            yAxis: { type: 'value', name: '万元' },
            series: [
                { name: '销售额', type: 'bar', data: [120000, 145000, 168000, 155000, 189000, 210000], itemStyle: { color: '#4F46E5' } },
                { name: '目标', type: 'line', data: [100000, 130000, 150000, 140000, 170000, 190000], lineStyle: { type: 'dashed' }, itemStyle: { color: '#10B981' } }
            ]
        };
        this.analysisChart.setOption(option);
    }
};

// 数据分析模块
const Analysis = {
    selectedType: 'trend',
    async run() {
        UI.showToast('正在分析数据...', 'info');
        const resultEl = document.getElementById('analysisResult');
        if (resultEl) resultEl.style.display = 'block';

        setTimeout(() => {
            Charts.initAnalysisChart();
            UI.showToast('分析完成！', 'success');
        }, 1500);
    },
    selectType(type) {
        this.selectedType = type;
        document.querySelectorAll('.analysis-card').forEach(card => card.classList.remove('selected'));
        event.target.closest('.analysis-card').classList.add('selected');
    }
};

// 对话模块
const Chat = {
    messages: [],
    async send() {
        const input = document.getElementById('chatInput');
        const content = input.value.trim();

        if (!content) return;

        this.add(content, 'user');
        input.value = '';

        try {
            const result = await ApiClient.chat.sendMessage({
                content: content,
                conversation_id: AppState.currentConversationId
            });

            if (result && result.data && result.data.conversation_id) {
                AppState.currentConversationId = result.data.conversation_id;
            }

            if (result && result.data) {
                this.add(result.data.content, 'bot', result.data.actions);
            } else {
                this.add('正在分析您的请求...', 'bot');
            }
        } catch (error) {
            const fallback = this.getBotResponse(content);
            this.add(fallback.text, 'bot', fallback.actions);
        }
    },
    add(content, type, actions = []) {
        const container = document.getElementById('chatMessages');
        const messageHtml = `
            <div class="chat-message ${type}">
                <div class="message-avatar ${type}">${type === 'bot' ? '🤖' : '👤'}</div>
                <div class="message-content">
                    <div class="message-bubble">${content}</div>
                </div>
            </div>
        `;
        container.insertAdjacentHTML('beforeend', messageHtml);
        container.scrollTop = container.scrollHeight;
    },
    getBotResponse(userInput) {
        const responses = [
            {
                text: `正在分析「${userInput}」。📊 我会帮你分析这些数据，看看有什么发现。`,
                actions: []
            },
            {
                text: `好的！我理解了。让我来帮你分析一下。从数据来看，最近的趋势不错哦！`,
                actions: []
            }
        ];
        return responses[Math.floor(Math.random() * responses.length)];
    }
};

// UI交互
const UI = {
    showToast(message, type = 'info') {
        const container = document.getElementById('toastContainer');
        const icons = { success: '✓', error: '✕', info: 'ℹ', warning: '⚠' };

        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `
            <div class="toast-icon">${icons[type]}</div>
            <div class="toast-message">${message}</div>
        `;

        container.appendChild(toast);
        setTimeout(() => toast.classList.add('show'), 10);
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    },
    async handleFileUpload(file) {
        UI.showToast('正在上传文件...', 'info');
        setTimeout(() => {
            UI.showToast('文件上传成功！', 'success');
            DataManager.datasets.push({
                id: Utils.generateId(),
                name: file.name,
                file_type: file.name.split('.').pop(),
                file_size: file.size,
                status: 'ready',
                created_at: Utils.getCurrentTime()
            });
            DataManager.renderDatasets();
        }, 1000);
    },
    updateUserInfo() {
        const avatarEl = document.querySelector('.user-avatar');
        const nameEl = document.querySelector('.user-name');
        const roleEl = document.querySelector('.user-role');

        if (AppState.currentUser) {
            if (avatarEl) avatarEl.textContent = (AppState.currentUser.full_name || AppState.currentUser.username || 'U')[0];
            if (nameEl) nameEl.textContent = AppState.currentUser.full_name || AppState.currentUser.username;
            if (roleEl) roleEl.textContent = '数据分析师';
        }
    },
    renderLoginForm() {
        return `
            <div class="form-group">
                <label>用户名</label>
                <input type="text" id="loginUsername" placeholder="请输入用户名" class="form-input">
            </div>
            <div class="form-group">
                <label>密码</label>
                <input type="password" id="loginPassword" placeholder="请输入密码" class="form-input">
            </div>
            <button class="btn btn-primary btn-full" onclick="handleLogin()">登录</button>
            <p class="form-footer">还没有账号？<a href="#" onclick="Navigation.showPage('register')">立即注册</a></p>
        `;
    },
    renderRegisterForm() {
        return `
            <div class="form-group">
                <label>用户名</label>
                <input type="text" id="regUsername" placeholder="请输入用户名" class="form-input">
            </div>
            <div class="form-group">
                <label>邮箱</label>
                <input type="email" id="regEmail" placeholder="请输入邮箱" class="form-input">
            </div>
            <div class="form-group">
                <label>姓名</label>
                <input type="text" id="regFullName" placeholder="请输入姓名" class="form-input">
            </div>
            <div class="form-group">
                <label>密码</label>
                <input type="password" id="regPassword" placeholder="请输入密码" class="form-input">
            </div>
            <button class="btn btn-primary btn-full" onclick="handleRegister()">注册</button>
            <p class="form-footer">已有账号？<a href="#" onclick="Navigation.showPage('login')">立即登录</a></p>
        `;
    }
};

// 数据管理
const DataManager = {
    async init() {
        const isAuth = await Auth.checkAuth();
        if (!isAuth) {
            this.initDemoData();
        }
    },
    initDemoData() {
        AppState.datasets = [
            { id: 'ds_001', name: 'Q1销售数据.csv', file_type: 'csv', file_size: 102400, rows: 1200, cols: 8, status: 'ready', created_at: '2026-05-04 09:30' },
            { id: 'ds_002', name: '用户行为数据.xlsx', file_type: 'xlsx', file_size: 512000, rows: 5000, cols: 12, status: 'ready', created_at: '2026-05-04 08:15' }
        ];
        AppState.projects = [
            { id: 'p_001', name: '销售数据分析', description: 'Q1-Q4 销售数据深度分析', created_at: '2026-05-01' },
            { id: 'p_002', name: '用户增长分析', description: '用户行为分析和增长策略', created_at: '2026-04-20' }
        ];
    },
    async loadDashboard() {
        try {
            const projectsResult = await ApiClient.projects.list();
            if (projectsResult.success && projectsResult.data) {
                AppState.projects = projectsResult.data.items || [];
            }
        } catch (error) {
            console.error('Load dashboard error:', error);
        }
    },
    async loadDatasets() {
        if (!AppState.selectedProject) return;
        try {
            const result = await ApiClient.datasets.list(AppState.selectedProject.id);
            if (result.success && result.data) {
                AppState.datasets = result.data.items || [];
            }
        } catch (error) {
            console.error('Load datasets error:', error);
        }
    },
    async createProject(name, description) {
        try {
            const result = await ApiClient.projects.create({ name, description });
            if (result.success && result.data) {
                AppState.selectedProject = result.data;
                AppState.projects.push(result.data);
                UI.showToast('项目创建成功！', 'success');
                return result.data;
            }
        } catch (error) {
            UI.showToast('创建项目失败', 'error');
        }
        return null;
    },
    renderDatasets() {
        const container = document.getElementById('datasetList');
        if (!container) return;
        container.innerHTML = AppState.datasets.map(ds => `
            <div class="dataset-item">
                <span class="dataset-name">${ds.name}</span>
                <span class="dataset-meta">${ds.file_type.toUpperCase()} • ${Utils.formatFileSize(ds.file_size)}</span>
                <span class="quality-badge success">${ds.status === 'ready' ? '✓ 就绪' : '处理中'}</span>
            </div>
        `).join('');
    }
};

// 事件绑定
const Events = {
    init() {
        document.addEventListener('DOMContentLoaded', async () => {
            await DataManager.init();

            // Setup analysis cards
            document.querySelectorAll('.analysis-card').forEach(card => {
                card.addEventListener('click', () => Analysis.selectType(card.dataset.type));
            });

            // Chat input
            const chatInput = document.getElementById('chatInput');
            if (chatInput) {
                chatInput.addEventListener('keydown', (e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        Chat.send();
                    }
                });
            }

            // File upload
            const uploadZone = document.getElementById('uploadZone');
            if (uploadZone) {
                uploadZone.addEventListener('dragover', (e) => {
                    e.preventDefault();
                    uploadZone.classList.add('dragover');
                });
                uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('dragover'));
                uploadZone.addEventListener('drop', (e) => {
                    e.preventDefault();
                    uploadZone.classList.remove('dragover');
                    if (e.dataTransfer.files.length > 0) {
                        UI.handleFileUpload(e.dataTransfer.files[0]);
                    }
                });
                const fileInput = document.createElement('input');
                fileInput.type = 'file';
                fileInput.accept = '.csv,.xlsx,.xls';
                fileInput.style.display = 'none';
                fileInput.addEventListener('change', (e) => {
                    if (e.target.files.length > 0) UI.handleFileUpload(e.target.files[0]);
                });
                uploadZone.parentElement.appendChild(fileInput);
                uploadZone.addEventListener('click', () => fileInput.click());
            }

            UI.showToast('欢迎使用 DataMind 智能数据分析平台！', 'success');
        });
    }
};

// 全局事件处理函数
async function handleLogin() {
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;
    if (!username || !password) {
        UI.showToast('请填写用户名和密码', 'warning');
        return;
    }
    const success = await Auth.login(username, password);
    if (success) {
        Navigation.showPage('welcome');
    }
}

async function handleRegister() {
    const username = document.getElementById('regUsername').value;
    const email = document.getElementById('regEmail').value;
    const fullName = document.getElementById('regFullName').value;
    const password = document.getElementById('regPassword').value;

    if (!username || !email || !password) {
        UI.showToast('请填写完整信息', 'warning');
        return;
    }

    const success = await Auth.register(username, email, password, fullName);
    if (success) {
        Navigation.showPage('login');
    }
}

// 导出全局函数
window.showPage = (page) => Navigation.showPage(page);
window.initMainChart = () => Charts.initMainChart();
window.changeChartType = (type) => Charts.changeType(type);
window.runAnalysis = () => Analysis.run();
window.sendMessage = () => Chat.send();
window.handleLogin = handleLogin;
window.handleRegister = handleRegister;
window.Auth = Auth;
window.UI = UI;
window.ApiClient = ApiClient;

// 初始化
Events.init();
