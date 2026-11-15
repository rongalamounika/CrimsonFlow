/**
 * CRIMSONFLOW – REQUESTER PORTAL CONTROLLER
 */

const RequesterApp = {
  // Load Requester Dashboard summary cards and recent requests
  async loadDashboard() {
    try {
      const res = await window.api.get('/dashboard/requester');
      if (res.success && res.data) {
        const { cards, recent_requests } = res.data;

        const user = window.api.getCurrentUser();
        const welcomeEl = document.getElementById('welcome-requester-name');
        if (welcomeEl && user && user.full_name) {
          welcomeEl.textContent = user.full_name;
        }

        const totalEl = document.getElementById('card-total-requests');
        const pendingEl = document.getElementById('card-pending-requests');
        const acceptedEl = document.getElementById('card-accepted-responses');
        const completedEl = document.getElementById('card-completed-requests');

        if (totalEl) totalEl.textContent = cards.total_requests || 0;
        if (pendingEl) pendingEl.textContent = cards.pending_requests || 0;
        if (acceptedEl) acceptedEl.textContent = cards.accepted_responses || 0;
        if (completedEl) completedEl.textContent = cards.completed_requests || 0;

        this.renderRecentRequestsTable(recent_requests);
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to load requester dashboard.', 'error');
    }
  },

  renderRecentRequestsTable(requests) {
    const tbody = document.getElementById('recent-requests-table-body');
    if (!tbody) return;

    if (!requests || requests.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="7">
            <div class="empty-state py-4">
              <i class="bi bi-file-earmark-medical empty-state-icon text-muted"></i>
              <div class="empty-state-title">No blood requests created yet</div>
              <div class="empty-state-text">Submit an emergency request to match with verified blood donors instantly.</div>
              <a href="create-request.html" class="btn btn-crimson btn-sm">
                <i class="bi bi-plus-circle"></i> Create Request
              </a>
            </div>
          </td>
        </tr>
      `;
      return;
    }

    tbody.innerHTML = requests.map(req => {
      const stClass = req.status.toLowerCase().replace(' ', '-');
      const emClass = req.emergency_level.toLowerCase();

      return `
        <tr>
          <td><span class="fw-bold">#REQ-${req.id}</span></td>
          <td>
            <div class="fw-bold">${req.patient_name}</div>
            <small class="text-muted"><i class="bi bi-hospital"></i> ${req.hospital_name}</small>
          </td>
          <td><span class="blood-group-badge" style="width: 32px; height: 32px; font-size: 0.85rem;">${req.blood_group}</span></td>
          <td><span class="fw-bold">${req.units_required}</span> unit(s)</td>
          <td><span class="badge-status ${emClass}">${req.emergency_level}</span></td>
          <td><span class="badge-status ${stClass}">${req.status}</span></td>
          <td class="text-end">
            <a href="track-request.html?id=${req.id}" class="btn btn-sm btn-outline-crimson rounded-pill px-3">
              <i class="bi bi-eye"></i> Track (${req.responses_count || 0})
            </a>
          </td>
        </tr>
      `;
    }).join('');
  },

  // Create new blood request
  async submitRequest(formData) {
    try {
      const res = await window.api.post('/requests', formData);
      if (res.success && res.data) {
        window.api.showToast(res.message || 'Blood request submitted successfully!', 'success');
        setTimeout(() => {
          window.location.href = `track-request.html?id=${res.data.id}`;
        }, 1200);
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to submit blood request.', 'error');
    }
  },

  // Load all requests for requester
  async loadMyRequests() {
    try {
      const res = await window.api.get('/requests/my-requests');
      if (res.success && res.data) {
        const requests = res.data.requests || [];
        const tbody = document.getElementById('my-requests-table-body');
        if (!tbody) return;

        if (requests.length === 0) {
          tbody.innerHTML = `
            <tr>
              <td colspan="8" class="text-center py-5">
                <i class="bi bi-inbox fs-2 text-muted d-block mb-2"></i>
                You haven't submitted any blood requests yet.
              </td>
            </tr>
          `;
          return;
        }

        tbody.innerHTML = requests.map(req => {
          const stClass = req.status.toLowerCase().replace(' ', '-');
          const emClass = req.emergency_level.toLowerCase();

          return `
            <tr>
              <td><span class="fw-bold">#REQ-${req.id}</span></td>
              <td>${req.patient_name}</td>
              <td><span class="blood-group-badge" style="width: 32px; height: 32px; font-size: 0.85rem;">${req.blood_group}</span></td>
              <td>${req.units_required} unit(s)</td>
              <td>${req.hospital_name}</td>
              <td><span class="badge-status ${emClass}">${req.emergency_level}</span></td>
              <td><span class="badge-status ${stClass}">${req.status}</span></td>
              <td class="text-end">
                <a href="track-request.html?id=${req.id}" class="btn btn-sm btn-outline-primary me-1">
                  <i class="bi bi-activity"></i> Track
                </a>
                ${['Pending', 'In Progress'].includes(req.status) ? `
                  <button class="btn btn-sm btn-outline-danger" onclick="RequesterApp.cancelRequest(${req.id})">
                    <i class="bi bi-x-circle"></i> Cancel
                  </button>
                ` : ''}
              </td>
            </tr>
          `;
        }).join('');
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to load requests.', 'error');
    }
  },

  // Track specific request details
  async trackRequest(requestId) {
    if (!requestId) return;

    try {
      const res = await window.api.get(`/requests/${requestId}`);
      if (res.success && res.data) {
        const req = res.data;

        // Populate fields
        const setTxt = (id, val) => {
          const el = document.getElementById(id);
          if (el) el.textContent = val || '—';
        };

        setTxt('track-req-id', `#REQ-${req.id}`);
        setTxt('track-patient-name', req.patient_name);
        setTxt('track-blood-group', req.blood_group);
        setTxt('track-units', `${req.units_required} Unit(s)`);
        setTxt('track-hospital', req.hospital_name);
        setTxt('track-location', req.hospital_location);
        setTxt('track-date', req.required_date);
        setTxt('track-contact', req.contact_number);
        setTxt('track-emergency', req.emergency_level);
        setTxt('track-notes', req.additional_information || 'None specified');

        // Status badge
        const stBadge = document.getElementById('track-status-badge');
        if (stBadge) {
          stBadge.textContent = req.status;
          stBadge.className = `badge-status ${req.status.toLowerCase().replace(' ', '-')}`;
        }

        // Stepper Progress
        this.updateStepper(req.status, (req.responses || []).length);

        // Cancel button state
        const cancelBtn = document.getElementById('track-cancel-btn');
        if (cancelBtn) {
          if (['Pending', 'In Progress'].includes(req.status)) {
            cancelBtn.classList.remove('d-none');
            cancelBtn.onclick = () => this.cancelRequest(req.id);
          } else {
            cancelBtn.classList.add('d-none');
          }
        }

        // Render donor responses
        this.renderDonorResponses(req.responses || []);
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to retrieve request details.', 'error');
    }
  },

  // Stepper UI helper
  updateStepper(status, responseCount) {
    const steps = ['step-created', 'step-notified', 'step-accepted', 'step-inprogress', 'step-completed'];
    steps.forEach(s => {
      const el = document.getElementById(s);
      if (el) el.classList.remove('active', 'completed');
    });

    const setCompleted = (id) => document.getElementById(id)?.classList.add('completed');
    const setActive = (id) => document.getElementById(id)?.classList.add('active');

    setCompleted('step-created');
    setCompleted('step-notified');

    if (responseCount > 0 || ['Accepted', 'In Progress', 'Completed'].includes(status)) {
      setCompleted('step-accepted');
    }

    if (status === 'In Progress') {
      setActive('step-inprogress');
    } else if (status === 'Completed') {
      setCompleted('step-inprogress');
      setCompleted('step-completed');
    } else if (status === 'Cancelled') {
      const stEl = document.getElementById('step-inprogress');
      if (stEl) stEl.innerHTML = '<span class="text-danger"><i class="bi bi-x-octagon"></i> Cancelled</span>';
    }
  },

  // Render donor responses
  renderDonorResponses(responses) {
    const container = document.getElementById('donor-responses-container');
    if (!container) return;

    if (!responses || responses.length === 0) {
      container.innerHTML = `
        <div class="empty-state py-4">
          <i class="bi bi-clock-history fs-3 text-muted d-block mb-2"></i>
          <div class="fw-bold">Awaiting Donor Responses</div>
          <p class="text-muted small">Notifications have been dispatched to verified matching donors. Responses will appear here in real time.</p>
        </div>
      `;
      return;
    }

    container.innerHTML = responses.map(r => {
      const donor = r.donor || {};
      const isAccepted = r.response_status === 'Accepted';
      const borderClass = isAccepted ? 'border-success' : 'border-danger';
      const badgeClass = isAccepted ? 'accepted' : 'rejected';

      return `
        <div class="cf-card mb-3 border-start ${borderClass} border-start-4">
          <div class="cf-card-body d-flex align-items-center justify-content-between flex-wrap gap-3">
            <div class="d-flex align-items-center gap-3">
              <span class="blood-group-badge">${donor.blood_group || '—'}</span>
              <div>
                <h6 class="mb-1">${donor.full_name || 'Anonymous Donor'}</h6>
                <div class="text-muted small">
                  <i class="bi bi-geo-alt"></i> ${donor.city || ''} (${donor.area || 'Area hidden'})
                </div>
                ${isAccepted ? `
                  <div class="mt-2 text-dark small fw-medium">
                    <span class="me-3"><i class="bi bi-telephone-fill text-success"></i> ${donor.phone || 'Consent hidden'}</span>
                    <span><i class="bi bi-envelope-fill text-primary"></i> ${donor.email || 'Consent hidden'}</span>
                  </div>
                ` : ''}
              </div>
            </div>
            <div class="text-end">
              <span class="badge-status ${badgeClass} mb-1 d-inline-block">${r.response_status}</span>
              <div class="text-muted small">${new Date(r.responded_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</div>
            </div>
          </div>
          ${r.response_message ? `
            <div class="bg-light px-3 py-2 border-top small text-secondary">
              <i class="bi bi-chat-quote-fill me-1"></i> "${r.response_message}"
            </div>
          ` : ''}
        </div>
      `;
    }).join('');
  },

  // Cancel request
  async cancelRequest(requestId) {
    if (!confirm('Are you sure you want to cancel this blood request?')) return;

    try {
      const res = await window.api.put(`/requests/${requestId}/status`, { status: 'Cancelled' });
      if (res.success) {
        window.api.showToast('Blood request cancelled successfully.', 'info');
        setTimeout(() => location.reload(), 1000);
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to cancel request.', 'error');
    }
  }
};

window.RequesterApp = RequesterApp;
