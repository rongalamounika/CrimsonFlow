/**
 * CRIMSONFLOW – AUTHENTICATION & ACCESS CONTROL
 */

const Auth = {
  // Returns base path relative to current HTML page location
  getBasePath() {
    const path = window.location.pathname;
    const isSubdir = path.includes('/donor/') || path.includes('/requester/') || path.includes('/admin/');

    // file:// protocol (opened directly from disk)
    if (window.location.protocol === 'file:') {
      return isSubdir ? '../' : './';
    }

    // On Vercel or any production host the path does NOT start with /frontend/
    // e.g. /login.html, /donor/dashboard.html, /admin/dashboard.html
    // On Flask dev server port 5000 OR Live Server with root=CrimsonFlow/ paths
    // start with /frontend/
    const hasFrontendPrefix = path.startsWith('/frontend/');

    if (hasFrontendPrefix) {
      // Served from project root (Flask :5000 or Live Server root=CrimsonFlow/)
      return isSubdir ? '/frontend/' : '/frontend/';
    }

    // Vercel / production OR Live Server root=frontend/ — paths are relative
    return isSubdir ? '../' : './';
  },

  // Redirect to corresponding dashboard based on user role
  redirectByRole(role) {
    const base = this.getBasePath();
    const cleanBase = base.endsWith('/') ? base : base + '/';

    if (role === 'admin') {
      window.location.href = `${cleanBase}admin/dashboard.html`;
    } else if (role === 'donor') {
      window.location.href = `${cleanBase}donor/dashboard.html`;
    } else if (role === 'requester') {
      window.location.href = `${cleanBase}requester/dashboard.html`;
    } else {
      window.location.href = `${cleanBase}index.html`;
    }
  },

  // Auth Guard: Enforces role permissions on protected pages
  guard(allowedRoles = []) {
    const user = window.api.getCurrentUser();
    const token = window.api.getToken();
    const base = this.getBasePath();
    const cleanBase = base.endsWith('/') ? base : base + '/';

    if (!token || !user) {
      window.api.clearSession();
      window.location.href = `${cleanBase}login.html`;
      return null;
    }

    if (allowedRoles.length > 0 && !allowedRoles.includes(user.role)) {
      window.api.showToast('Access denied: Unauthorized role.', 'error');
      setTimeout(() => {
        Auth.redirectByRole(user.role);
      }, 1000);
      return null;
    }

    // Update common dashboard topbar user details if elements present
    document.addEventListener('DOMContentLoaded', () => {
      const nameEl = document.getElementById('topbar-user-name');
      const roleEl = document.getElementById('topbar-user-role');
      const bgBadge = document.getElementById('topbar-blood-badge');

      if (nameEl) nameEl.textContent = user.full_name;
      if (roleEl) roleEl.textContent = user.role.toUpperCase();
      if (bgBadge && user.blood_group) {
        bgBadge.textContent = user.blood_group;
        bgBadge.classList.remove('d-none');
      }
    });

    return user;
  },

  // Login handler
  async login(email, password) {
    try {
      const response = await window.api.post('/auth/login', { email, password }, false);
      if (response.success && response.data) {
        window.api.setToken(response.data.access_token);
        window.api.setCurrentUser(response.data.user);
        window.api.showToast(response.message || 'Login successful!', 'success');
        setTimeout(() => {
          Auth.redirectByRole(response.data.user.role);
        }, 800);
        return response.data;
      }
      throw new Error(response.message || 'Login failed.');
    } catch (err) {
      window.api.showToast(err.message || 'Login failed.', 'error');
      throw err;
    }
  },

  // Register handler
  async register(registrationData) {
    try {
      const response = await window.api.post('/auth/register', registrationData, false);
      if (response.success && response.data) {
        window.api.setToken(response.data.access_token);
        window.api.setCurrentUser(response.data.user);
        window.api.showToast('Account created successfully!', 'success');
        setTimeout(() => {
          Auth.redirectByRole(response.data.user.role);
        }, 1000);
        return response.data;
      }
      throw new Error(response.message || 'Registration failed.');
    } catch (err) {
      window.api.showToast(err.message || 'Registration failed.', 'error');
      throw err;
    }
  },

  // Logout handler
  async logout() {
    try {
      await window.api.post('/auth/logout', {});
    } catch (e) {
      // Continue client cleanup even if network fails
    }
    window.api.clearSession();
    window.api.showToast('Logged out successfully.', 'info');
    const base = this.getBasePath();
    const cleanBase = base.endsWith('/') ? base : base + '/';
    setTimeout(() => {
      window.location.href = `${cleanBase}login.html`;
    }, 500);
  }
};

window.Auth = Auth;
