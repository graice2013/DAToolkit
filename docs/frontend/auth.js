/**
 * Authentication module
 */
const Auth = {
    /**
     * Login function
     */
    async login(username, password) {
        try {
            const result = await ApiClient.auth.login({ username, password });
            if (result.success && result.data) {
                ApiClient.setToken(result.data.access_token);
                localStorage.setItem('refreshToken', result.data.refresh_token);
                localStorage.setItem('user', JSON.stringify(result.data.user));
                AppState.currentUser = result.data.user;
                AppState.isAuthenticated = true;
                UI.updateUserInfo();
                UI.showToast('登录成功！', 'success');
                return true;
            }
        } catch (error) {
            UI.showToast(error.message || '登录失败', 'error');
        }
        return false;
    },

    /**
     * Register function
     */
    async register(username, email, password, fullName) {
        try {
            const result = await ApiClient.auth.register({
                username, email, password, full_name: fullName
            });
            if (result.success) {
                UI.showToast('注册成功！请登录', 'success');
                return true;
            }
        } catch (error) {
            UI.showToast(error.message || '注册失败', 'error');
        }
        return false;
    },

    /**
     * Logout function
     */
    logout() {
        ApiClient.setToken(null);
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        localStorage.removeItem('user');
        AppState.currentUser = null;
        AppState.isAuthenticated = false;
        UI.showToast('已退出登录', 'info');
        Navigation.showPage('welcome');
    },

    /**
     * Check authentication status
     */
    async checkAuth() {
        const token = localStorage.getItem('accessToken');
        const userStr = localStorage.getItem('user');
        if (token && userStr) {
            try {
                ApiClient.setToken(token);
                const result = await ApiClient.auth.me();
                if (result.success && result.data) {
                    AppState.currentUser = result.data;
                    AppState.isAuthenticated = true;
                    UI.updateUserInfo();
                    return true;
                }
            } catch (error) {
                // Token invalid
                this.logout();
            }
        }
        return false;
    }
};
