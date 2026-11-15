/**
 * CRIMSONFLOW – ADMIN PORTAL CONTROLLER
 */

const AdminApp = {
  // Load Admin Dashboard summary statistics & charts
  async loadDashboard() {
    try {
      const res = await window.api.get('/admin/dashboard');
      if (res.success && res.data) {
        const { metrics, charts, recent_pending_donors, recent_activity_logs } = res.data;

        // KPI Metric Cards
        const setTxt = (id, val) => {
          const el = document.getElementById(id);
          if (el) el.textContent = val ?? 0;
        };

        setTxt('admin-total-users', metrics.total_users);
        setTxt('admin-total-donors', metrics.total_donors);
        setTxt('admin-verified-donors', metrics.verified_donors);
        setTxt('admin-pending-verifications', metrics.pending_verifications);
        setTxt('admin-total-requests', metrics.total_requests);
        setTxt('admin-pending-requests', metrics.pending_requests);
        setTxt('admin-completed-requests', metrics.completed_requests);
        setTxt('admin-units-donated', metrics.total_units_donated);

        // Initialize Chart.js
        if (window.DashboardCharts) {
          window.DashboardCharts.init(charts);
        }

        // Render recent pending donor verifications
        this.renderPendingDonorsTable(recent_pending_donors);

        // Render recent activity logs
        this.renderActivityLogs(recent_activity_logs, 'admin-recent-logs');
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to load admin dashboard.', 'error');
    }
  },

  renderPendingDonorsTable(donors) {
    const tbody = document.getElementById('pending-donors-table-body');
    if (!tbody) return;

    if (!donors || donors.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" class="text-center py-4 text-muted"><i class="bi bi-check2-all text-success fs-4 d-block mb-1"></i>All donor verifications are up to date!</td></tr>`;
      return;
    }

    tbody.innerHTML = donors.map(d => `
      <tr>
        <td>
          <div class="fw-bold">${d.full_name || 'N/A'}</div>
          <small class="text-muted">${d.email || ''}</small>
        </td>
        <td><span class="blood-group-badge" style="width: 30px; height: 30px; font-size: 0.8rem;">${d.blood_group}</span></td>
        <td>${d.age} yrs (${d.gender || '—'})</td>
        <td>${d.city || ''}, ${d.area || ''}</td>
        <td><span class="badge-status pending">Pending</span></td>
        <td class="text-end">
          <button class="btn btn-sm btn-success rounded-pill px-2 me-1" onclick="AdminApp.verifyDonor(${d.id}, 'Verified')">
            <i class="bi bi-check-lg"></i> Approve
          </button>
          <button class="btn btn-sm btn-outline-danger rounded-pill px-2" onclick="AdminApp.verifyDonor(${d.id}, 'Rejected')">
            <i class="bi bi-x-lg"></i> Reject
          </button>
        </td>
      </tr>
    `).join('');
  },

  renderActivityLogs(logs, containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    if (!logs || logs.length === 0) {
      container.innerHTML = `<div class="text-muted text-center py-3">No activity logs recorded yet.</div>`;
      return;
    }

    container.innerHTML = logs.map(l => `
      <div class="d-flex align-items-start gap-3 py-2 border-bottom">
        <div class="rounded-circle p-2 bg-light text-primary">
          <i class="bi bi-clock-history"></i>
        </div>
        <div class="flex-grow-1">
          <div class="d-flex justify-content-between">
            <strong class="text-sm">${l.action}</strong>
            <small class="text-muted">${new Date(l.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</small>
          </div>
          <div class="text-secondary small">${l.description}</div>
        </div>
      </div>
    `).join('');
  },

  // Verify or Reject Donor
  async verifyDonor(donorId, status) {
    if (!confirm(`Are you sure you want to mark this donor as ${status}?`)) return;

    try {
      const res = await window.api.put(`/admin/donors/${donorId}/verify`, { status });
      if (res.success) {
        window.api.showToast(`Donor marked as ${status} successfully.`, 'success');
        setTimeout(() => location.reload(), 800);
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to update donor status.', 'error');
    }
  },

  // Toggle User Active / Suspended Status
  async toggleUserStatus(userId, currentStatus) {
    const action = currentStatus ? 'suspend' : 'activate';
    if (!confirm(`Are you sure you want to ${action} this user account?`)) return;

    try {
      const res = await window.api.put(`/admin/users/${userId}/status`, { is_active: !currentStatus });
      if (res.success) {
        window.api.showToast(`User account ${action}d successfully.`, 'info');
        setTimeout(() => location.reload(), 800);
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to update user status.', 'error');
    }
  },

  // Record Donation Completion
  async recordDonation(formData) {
    try {
      const res = await window.api.post('/admin/donations', formData);
      if (res.success) {
        window.api.showToast('Blood donation confirmed and recorded successfully!', 'success');
        setTimeout(() => location.reload(), 1000);
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to record donation.', 'error');
    }
  }
};

window.AdminApp = AdminApp;
