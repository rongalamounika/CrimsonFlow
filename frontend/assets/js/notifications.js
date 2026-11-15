/**
 * CRIMSONFLOW – NOTIFICATIONS CONTROLLER
 */

const Notifications = {
  async fetchUnreadCount() {
    try {
      const res = await window.api.get('/notifications');
      if (res.success && res.data) {
        const badge = document.getElementById('notif-badge');
        if (badge) {
          if (res.data.unread_count > 0) {
            badge.textContent = res.data.unread_count;
            badge.classList.remove('d-none');
          } else {
            badge.classList.add('d-none');
          }
        }
        return res.data;
      }
    } catch (e) {
      // Suppress background poll errors
    }
  },

  async markAsRead(id, element) {
    try {
      await window.api.put(`/notifications/${id}/read`, {});
      if (element) {
        element.classList.remove('unread');
        const badge = element.querySelector('.badge-unread');
        if (badge) badge.remove();
      }
      this.fetchUnreadCount();
      window.api.showToast('Notification marked as read', 'info');
    } catch (err) {
      window.api.showToast('Failed to mark notification as read', 'error');
    }
  },

  async markAllAsRead() {
    try {
      await window.api.put('/notifications/read-all', {});
      this.fetchUnreadCount();
      window.api.showToast('All notifications marked as read', 'success');
      // Reload notifications if on notifications page
      if (typeof window.loadNotificationsList === 'function') {
        window.loadNotificationsList();
      }
    } catch (err) {
      window.api.showToast('Failed to mark all as read', 'error');
    }
  },

  formatTime(isoString) {
    if (!isoString) return '';
    const date = new Date(isoString);
    const now = new Date();
    const diffMs = now - date;
    const diffSec = Math.floor(diffMs / 1000);
    const diffMin = Math.floor(diffSec / 60);
    const diffHrs = Math.floor(diffMin / 60);
    const diffDays = Math.floor(diffHrs / 24);

    if (diffMin < 1) return 'Just now';
    if (diffMin < 60) return `${diffMin}m ago`;
    if (diffHrs < 24) return `${diffHrs}h ago`;
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays}d ago`;
    return date.toLocaleDateString();
  },

  init() {
    this.fetchUnreadCount();
    // Poll unread count every 30 seconds
    setInterval(() => this.fetchUnreadCount(), 30000);
  }
};

document.addEventListener('DOMContentLoaded', () => {
  if (window.api && window.api.getToken()) {
    Notifications.init();
  }
});

window.Notifications = Notifications;
