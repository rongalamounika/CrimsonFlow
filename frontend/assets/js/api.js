/**
 * CRIMSONFLOW – CENTRALIZED API CLIENT & UI NOTIFICATIONS
 */

class ApiClient {
  getBaseUrl() {
    return window.CONFIG?.API_BASE_URL || `${window.location.origin}/api`;
  }

  getToken() {
    return localStorage.getItem(window.CONFIG?.TOKEN_KEY || 'crimsonflow_token');
  }

  setToken(token) {
    if (token) {
      localStorage.setItem(window.CONFIG?.TOKEN_KEY || 'crimsonflow_token', token);
    } else {
      localStorage.removeItem(window.CONFIG?.TOKEN_KEY || 'crimsonflow_token');
    }
  }

  getCurrentUser() {
    const userStr = localStorage.getItem(window.CONFIG?.USER_KEY || 'crimsonflow_user');
    try {
      return userStr ? JSON.parse(userStr) : null;
    } catch (e) {
      return null;
    }
  }

  setCurrentUser(user) {
    if (user) {
      localStorage.setItem(window.CONFIG?.USER_KEY || 'crimsonflow_user', JSON.stringify(user));
    } else {
      localStorage.removeItem(window.CONFIG?.USER_KEY || 'crimsonflow_user');
    }
  }

  clearSession() {
    localStorage.removeItem(window.CONFIG?.TOKEN_KEY || 'crimsonflow_token');
    localStorage.removeItem(window.CONFIG?.USER_KEY || 'crimsonflow_user');
  }

  async request(endpoint, options = {}) {
    const {
      method = 'GET',
      body = null,
      requiresAuth = true,
      headers = {}
    } = options;

    const base = this.getBaseUrl();
    const cleanBase = base.endsWith('/') ? base.slice(0, -1) : base;
    const url = `${cleanBase}${endpoint.startsWith('/') ? endpoint : '/' + endpoint}`;

    const requestHeaders = {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
      ...headers
    };

    if (requiresAuth) {
      const token = this.getToken();
      if (token) {
        requestHeaders['Authorization'] = `Bearer ${token}`;
      }
    }

    const fetchConfig = {
      method,
      headers: requestHeaders
    };

    if (body && ['POST', 'PUT', 'PATCH', 'DELETE'].includes(method.toUpperCase())) {
      fetchConfig.body = JSON.stringify(body);
    }

    // Show cold-start hint if server takes > 5 s (Render free tier)
    let coldStartTimer = null;
    if (requiresAuth) {
      coldStartTimer = setTimeout(() => {
        this.showToast('Server is waking up… please wait a moment.', 'info', 10000);
      }, 5000);
    }

    try {
      const response = await fetch(url, fetchConfig);
      clearTimeout(coldStartTimer);
      const data = await response.json().catch(() => ({}));

      // Handle session expiry, unauthenticated, or missing account
      const isAuthError = response.status === 401 ||
        (response.status === 404 && requiresAuth && (data.message || '').toLowerCase().includes('account not found')) ||
        (response.status === 403 && requiresAuth && (data.message || '').toLowerCase().includes('deactivated'));

      if (isAuthError) {
        this.clearSession();
        // Redirect to login if on protected dashboard page
        const path = window.location.pathname;
        if (path.includes('/donor/') || path.includes('/requester/') || path.includes('/admin/')) {
          this.showToast('Session expired. Please log in again.', 'warning');
          setTimeout(() => {
            const base = window.Auth ? window.Auth.getBasePath() : '../';
            const cleanBase = base.endsWith('/') ? base : base + '/';
            window.location.href = `${cleanBase}login.html`;
          }, 1200);
        }
        throw new Error(data.message || 'Unauthorized access. Please login.');
      }

      if (!response.ok) {
        const errorMsg = data.message || `Request failed with status ${response.status}`;
        throw new Error(errorMsg);
      }

      return data;
    } catch (error) {
      clearTimeout(coldStartTimer);
      console.error(`[API Error] ${method} ${endpoint}:`, error);
      throw error;
    }
  }

  get(endpoint, requiresAuth = true) {
    return this.request(endpoint, { method: 'GET', requiresAuth });
  }

  post(endpoint, body, requiresAuth = true) {
    return this.request(endpoint, { method: 'POST', body, requiresAuth });
  }

  put(endpoint, body, requiresAuth = true) {
    return this.request(endpoint, { method: 'PUT', body, requiresAuth });
  }

  delete(endpoint, requiresAuth = true) {
    return this.request(endpoint, { method: 'DELETE', requiresAuth });
  }

  // Toast Notification System
  showToast(message, type = 'info', duration = 4000) {
    let container = document.getElementById('toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toast-container';
      document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `cf-toast ${type}`;

    let iconClass = 'bi-info-circle-fill text-primary';
    if (type === 'success') iconClass = 'bi-check-circle-fill text-success';
    if (type === 'error' || type === 'danger') iconClass = 'bi-exclamation-triangle-fill text-danger';
    if (type === 'warning') iconClass = 'bi-exclamation-circle-fill text-warning';

    toast.innerHTML = `
      <i class="bi ${iconClass} fs-5"></i>
      <div class="flex-grow-1 text-sm font-medium" style="font-size: 0.92rem;">${message}</div>
      <button type="button" class="btn-close btn-close-sm ms-2" aria-label="Close"></button>
    `;

    toast.querySelector('.btn-close').addEventListener('click', () => {
      toast.remove();
    });

    container.appendChild(toast);

    setTimeout(() => {
      if (toast.parentElement) {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
      }
    }, duration);
  }
}

window.api = new ApiClient();
