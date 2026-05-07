/**
 * DataMind - 智能数据分析平台 - 应用入口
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
        if (bytes < 1024*1024) return (bytes / 1024).toFixed(1) + ' KB';
        return (bytes / 1024 / 1024).toFixed(1) + ' MB';
    },
    getCurrentTime() {
        return new Date().toLocaleString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
        });
    },
    generateId() {
        return 'id_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }
};

// 页面导航
const Navigation = {
    showPage(pageName) {
        const pages = ['welcome', 'import', 'analysis', 'visualization', 'report', 'assistant'];
        const titles = {
            'welcome': '首页',
            'import': '数据导入',
            'analysis': '数据分析',
            'visualization': '数据可视化',
            'report': '报告生成',
            'assistant': 'AI智能助手'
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

        switch(type) {
            case 'bar':
                return {
                    ...baseOption,
                    series: [
                        { name: '华东区', type: 'bar', data: [8200, 9320, 9010, 9340, 12900, 13300], itemStyle: { color: '#4F46E5' } },
                        { name: '华北区', type: 'bar', data: [6200, 7320, 7010, 7340, 10900, 11300], itemStyle: { color: '#10B981' } },
                        { name: '华南区', type: 'bar', data: [7200, 8320, 8010, 8340, 11900, 12300], itemStyle: { color: '#F59E0B' } }
                    ]
                };
            case 'line':
                return {
                    ...baseOption,
                    series: [
                        { name: '华东区', type: 'line', data: [8200, 9320, 9010, 9340, 12900, 13300], smooth: true, itemStyle: { color: '#4F46E5' } },
                        { name: '华北区', type: 'line', data: [6200, 7320, 7010, 7340, 10900, 11300], smooth: true, itemStyle: { color: '#10B981' } },
                        { name: '华南区', type: 'line', data: [7200, 8320, 8010, 8340, 11900, 12300], smooth: true, itemStyle: { color: '#F59E0B' } }
                    ]
                };
            case 'pie':
                return {
                    series: [{
                        type: 'pie',
                        radius: ['40%', '70%'],
                        avoidLabelOverlap: false,
                        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
                        label: { show: true, formatter: '{b}: {c}万 ({d}%)' },
                        data: [
                            { value: 58000, name: '华东区', itemStyle: { color: '#4F46E5' } },
                            { value: 45000, name: '华北区', itemStyle: { color: '#10B981' } },
                            { value: 48000, name: '华南区', itemStyle: { color: '#F59E0B' } },
                            { value: 32000, name: '西南区', itemStyle: { color: '#EF4444' } },
                            { value: 21000, name: '西北区', itemStyle: { color: '#8B5CF6' } }
                        ]
                    }]
                };
            case 'scatter':
                return {
                    tooltip: { trigger: 'item' },
                    xAxis: { type: 'value', name: '销售额(万)' },
                    yAxis: { type: 'value', name: '订单数' },
                    series: [{
                        type: 'scatter', symbolSize: 20,
                        data: [[8200, 320], [9320, 380], [9010, 350], [9340, 360], [6200, 250], [7320, 290], [7010, 270], [7340, 280], [7200, 280], [8320, 320], [8010, 310], [8340, 330]],
                        itemStyle: { color: '#4F46E5' }
                    }]
                };
            case 'radar':
                return {
                    radar: {
                        indicator: [
                            { name: '销售能力', max: 100 },
                            { name: '客户满意度', max: 100 },
                            { name: '市场占有率', max: 100 },
                            { name: '增长率', max: 100 },
                            { name: '品牌影响力', max: 100 }
                        ]
                    },
                    series: [{
                        type: 'radar',
                        data: [
                            { value: [85, 90, 78, 85, 80], name: '华东区', areaStyle: { color: 'rgba(79, 70, 229, 0.3)' }, itemStyle: { color: '#4F46E5' } },
                            { value: [75, 85, 82, 78, 75], name: '华北区', areaStyle: { color: 'rgba(16, 185, 129, 0.3)' }, itemStyle: { color: '#10B981' } }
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
                {
                    name: '销售额', type: 'bar', data: [8200, 9320, 9010, 9340, 12900, 13300], itemStyle: { color: '#4F46E5' } },
                    {
                    name: '目标', type: 'line', data: [8000, 9000, 9000, 9000, 12000, 13000], lineStyle: { type: 'dashed' }, itemStyle: { color: '#10B981' } }
            ]
        };
        this.analysisChart.setOption(option);
    }
};

// 数据分析模块
const Analysis = {
    selectedType: 'trend',
    async run() {
        if (!AppState.selectedProject) {
            UI.showToast('请先选择一个项目', 'warning');
            return;
        }
        
        UI.showToast('正在分析数据...', 'info');
        document.getElementById('analysisResult').style.display = 'block';
        
        try {
            const analysisData = {
                name: `分析_${new Date().toLocaleDateString()}`,
                project_id: AppState.selectedProject.id,
                analysis_type: this.selectedType,
                config: {}
            };
            
            const result = await ApiClient.analysis.create(analysisData);
            
            setTimeout(() => {
                Charts.initAnalysisChart();
                UI.showToast('分析完成！', 'success');
            }, 1000);
        } catch (error) {
            UI.showToast(`分析失败: ${error.message}`, 'error');
        }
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
            const response = await ApiClient.chat.sendMessage({
                content: content,
                conversation_id: AppState.currentConversationId
            });
            
            if (response.data && response.data.conversation_id) {
                AppState.currentConversationId = response.data.conversation_id;
            }
            
            if (response.data) {
                this.add(response.data.content, 'bot', response.data.actions);
            }
        } catch (error) {
            const fallbackResponse = this.getBotResponse(content);
            this.add(fallbackResponse.text, 'bot', fallbackResponse.actions);
        }
    },
    add(content, type, actions = []) {
        const container = document.getElementById('chatMessages');
        const time = new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
        
        let actionsHtml = '';
        if (actions && actions.length > 0) {
            actionsHtml = `
                <div style="margin-top: 12px; display: flex; gap: 8px; flex-wrap: wrap;">
                    ${actions.map(action => 
                        `<button class="btn btn-secondary" style="padding: 6px 12px; font-size: 13px;" onclick="UI.showToast('功能开发中'); ">${action.label}</button>`
                    ).join('')}
                </div>
            `;
        }
        
        const messageHtml = `
            <div class="chat-message ${type}">
                <div class="message-avatar ${type}">${type === 'bot' ? '🤖' : '👤'}</div>
                <div class="message-content">
                    <div class="message-bubble">
                        ${content}
                        ${actionsHtml}
                    </div>
                </div>
            </div>
        `;
        
        container.insertAdjacentHTML('beforeend', messageHtml);
        container.scrollTop = container.scrollHeight;
    },
    getBotResponse(userInput) {
        const responses = [
            {
                text: `正在分析"${userInput}"。<br><br>📊 数据概况：<br>• 总记录数：12,856 条<br>• 时间范围：2026-01-01 至 2026-03-31<br>• 涉及区域：6 个大区<br><br>下一步你想做什么分析？`,
                actions: [{ label: '开始分析' }, { label: '查看详情' }]
            },
            {
                text: `根据分析，主要发现：<br><br>💰 **核心指标**<br>• 总销售额：2,856万元 (+23.5% 环比增长<br>• 完成率：108% (超出目标8%)<br>• 转化率：3.2%<br><br>📈 **趋势判断**<br>• 连续3个月正增长<br>• 增速呈上升趋势<br><br>需要详细报告吗？`,
                actions: [{ label: '生成报告' }, { label: '查看详情' }]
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
        if (!AppState.selectedProject) {
            UI.showToast('请先创建或选择一个项目', 'warning');
            return;
        }
        
        UI.showToast('正在上传文件...', 'info');
        
        try {
            const result = await ApiClient.datasets.upload(file, AppState.selectedProject.id);
            UI.showToast('文件上传成功！', 'success');
            DataManager.loadDatasets();
        } catch (error) {
            UI.showToast(`上传失败: ${error.message}`, 'error');
        }
    },
    updateUserInfo() {
        if (AppState.currentUser) {
            const userAvatar = document.querySelector('.user-avatar');
            const userName = document.querySelector('.user-name');
            const userRole = document.querySelector('.user-role');
            
            if (userAvatar) userAvatar.textContent = AppState.currentUser.full_name ? AppState.currentUser.full_name[0] : '用';
            if (userName) userName.textContent = AppState.currentUser.full_name || AppState.currentUser.username;
            if (userRole) userRole.textContent = '数据分析师';
        }
    }
};

// 数据管理
const DataManager = {
    async init() {
        const savedToken = localStorage.getItem('accessToken');
        if (savedToken) {
            ApiClient.setToken(savedToken);
            await this.checkAuth();
        }
        
        if (!AppState.isAuthenticated) {
            this.initDemoData();
        }
    },
    
    initDemoData() {
        AppState.datasets = [
            { id: 'ds_001', name: 'Q1销售数据.xlsx', file_type: 'Excel', file_size: 2.4, rows: 12856, cols: 15, status: 'ready', created_at: '2026-05-04 09:30' },
            { id: 'ds_002', name: '用户行为日志.csv', file_type: 'CSV', file_size: 15.8, rows: 156234, cols: 20, status: 'ready', created_at: '2026-05-04 08:15' }
        ];
        
        AppState.projects = [
            { id: 'p_001', name: 'Q1销售分析', description: '第一季度销售数据深入分析', created_at: '2026-05-01' },
            { id: 'p_002', name: '用户增长研究', description: '用户行为分析研究', created_at: '2026-04-20' }
        ];
    },
    
    async checkAuth() {
        try {
            const result = await ApiClient.auth.me();
            AppState.currentUser = result.data;
            AppState.isAuthenticated = true;
            UI.updateUserInfo();
            UI.showToast('欢迎回来！', 'success');
            this.loadDashboard();
        } catch (error) {
            ApiClient.setToken(null);
        }
    },
    
    async loadDashboard() {
        try {
            await Promise.all([
                this.loadProjects(),
                this.loadDatasets()
            ]);
        } catch (error) {
            console.error('Load dashboard error:', error);
        }
    },
    
    async loadProjects() {
        try {
            const result = await ApiClient.projects.list();
            if (result.data) {
                AppState.projects = result.data.items || [];
            }
        } catch (error) {
            console.error('Load projects error:', error);
        }
    },
    
    async loadDatasets() {
        if (!AppState.selectedProject) return;
        
        try {
            const result = await ApiClient.datasets.list(AppState.selectedProject.id);
            if (result.data) {
                AppState.datasets = result.data.items || [];
            }
        } catch (error) {
            console.error('Load datasets error:', error);
        }
    },
    
    async createProject(name, description) {
        try {
            const result = await ApiClient.projects.create({
                name: name,
                description: description
            });
            AppState.selectedProject = result.data;
            UI.showToast('项目创建成功！', 'success');
            return result.data;
        } catch (error) {
            UI.showToast(`创建项目失败: ${error.message}`, 'error');
            throw error;
        }
    }
};

// 事件绑定
const Events = {
    init() {
        document.addEventListener('DOMContentLoaded', async () => {
            await DataManager.init();
            
            document.querySelectorAll('.analysis-card').forEach(card => {
                card.addEventListener('click', () => Analysis.selectType(card.dataset.type));
            });
            
            const chatInput = document.getElementById('chatInput');
            if (chatInput) {
                chatInput.addEventListener('input', () => {
                    chatInput.style.height = 'auto';
                    chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + 'px';
                });
                
                chatInput.addEventListener('keydown', (e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        Chat.send();
                    }
                });
            }
            
            const uploadZone = document.getElementById('uploadZone');
            if (uploadZone) {
                uploadZone.addEventListener('dragover', (e) => {
                    e.preventDefault();
                    uploadZone.classList.add('dragover');
                });
                
                uploadZone.addEventListener('dragleave', () => {
                    uploadZone.classList.remove('dragover');
                });
                
                uploadZone.addEventListener('drop', (e) => {
                    e.preventDefault();
                    uploadZone.classList.remove('dragover');
                    if (e.dataTransfer.files.length > 0) {
                        UI.handleFileUpload(e.dataTransfer.files[0]);
                    }
                });
                
                const fileInput = document.createElement('input');
                fileInput.type = 'file';
                fileInput.accept = '.csv,.xlsx,.xls,.json';
                fileInput.style.display = 'none';
                fileInput.addEventListener('change', (e) => {
                    if (e.target.files.length > 0) {
                        UI.handleFileUpload(e.target.files[0]);
                    }
                });
                uploadZone.parentElement.appendChild(fileInput);
                
                uploadZone.addEventListener('click', () => {
                    fileInput.click();
                });
            }
            
            UI.showToast('欢迎使用 DataMind 智能数据分析平台！', 'success');
        });
    }
};

// 导出全局函数供HTML调用
window.showPage = (page) => Navigation.showPage(page);
window.initMainChart = () => Charts.initMainChart();
window.changeChartType = (type) => Charts.changeType(type);
window.runAnalysis = () => Analysis.run();
window.sendMessage = () => Chat.send();
window.sendChat = () => Chat.send();
window.UI = UI;
window.ApiClient = ApiClient;

// 初始化应用
Events.init();
