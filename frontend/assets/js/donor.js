/**
 * CRIMSONFLOW – DONOR PORTAL CONTROLLER
 */

const DonorApp = {
  // Load donor dashboard summary cards and recent matching requests
  async loadDashboard() {
    try {
      const res = await window.api.get('/dashboard/donor');
      if (res.success && res.data) {
        const { cards, profile, recent_matching_requests } = res.data;

        // Welcome Banner
        const welcomeEl = document.getElementById('welcome-donor-name');
        if (welcomeEl && profile && profile.full_name) {
          welcomeEl.textContent = profile.full_name;
        }

        // Cards
        const bgEl = document.getElementById('card-blood-group');
        const availEl = document.getElementById('card-availability');
        const verifEl = document.getElementById('card-verification');
        const matchingEl = document.getElementById('card-matching-count');
        const acceptedEl = document.getElementById('card-accepted-count');
        const completedEl = document.getElementById('card-completed-count');
        const availSwitch = document.getElementById('donor-availability-switch');

        if (bgEl) bgEl.textContent = cards.blood_group || 'N/A';
        if (verifEl) {
          verifEl.textContent = cards.verification_status;
          verifEl.className = `badge-status ${cards.verification_status.toLowerCase()}`;
        }
        if (availEl) {
          availEl.textContent = cards.availability_status ? 'Available' : 'Unavailable';
          availEl.className = `badge-status ${cards.availability_status ? 'available' : 'unavailable'}`;
        }
        if (availSwitch) {
          availSwitch.checked = Boolean(cards.availability_status);
        }
        if (matchingEl) matchingEl.textContent = cards.matching_requests_count || 0;
        if (acceptedEl) acceptedEl.textContent = cards.accepted_requests_count || 0;
        if (completedEl) completedEl.textContent = cards.completed_donations_count || 0;

        // Render recent matching requests table
        this.renderMatchingRequestsTable(recent_matching_requests, 'recent-matching-table-body');
      }
    } catch (err) {
      const tbody = document.getElementById('recent-matching-table-body');
      if (tbody) {
        tbody.innerHTML = `<tr><td colspan="6" class="text-center py-4 text-muted"><i class="bi bi-inbox fs-2 d-block mb-2"></i>${err.message || 'Unable to load requests.'}</td></tr>`;
      }
      window.api.showToast(err.message || 'Failed to load donor dashboard.', 'error');
    }
  },

  // Toggle availability status
  async toggleAvailability(checked) {
    try {
      const res = await window.api.put('/donors/availability', { availability_status: checked });
      if (res.success) {
        window.api.showToast(res.message || 'Availability updated.', 'success');
        const availEl = document.getElementById('card-availability');
        if (availEl) {
          availEl.textContent = checked ? 'Available' : 'Unavailable';
          availEl.className = `badge-status ${checked ? 'available' : 'unavailable'}`;
        }
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to update availability status.', 'error');
    }
  },

  // Render matching requests in tables
  renderMatchingRequestsTable(requests, containerId) {
    const tbody = document.getElementById(containerId);
    if (!tbody) return;

    if (!requests || requests.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="7">
            <div class="empty-state py-4">
              <i class="bi bi-droplet-half empty-state-icon text-muted"></i>
              <div class="empty-state-title">No matching blood requests right now</div>
              <div class="empty-state-text">When a patient requires your blood group, it will appear here immediately.</div>
            </div>
          </td>
        </tr>
      `;
      return;
    }

    tbody.innerHTML = requests.map(req => {
      let actionButtons = '';
      if (!req.my_response) {
        actionButtons = `
          <button class="btn btn-sm btn-success rounded-pill px-3 me-1" onclick="DonorApp.openRespondModal(${req.id}, 'Accepted', '${req.patient_name}', '${req.hospital_name}')">
            <i class="bi bi-check-lg"></i> Accept
          </button>
          <button class="btn btn-sm btn-outline-danger rounded-pill px-3" onclick="DonorApp.openRespondModal(${req.id}, 'Rejected', '${req.patient_name}', '${req.hospital_name}')">
            <i class="bi bi-x-lg"></i> Decline
          </button>
        `;
      } else {
        const badgeClass = req.my_response === 'Accepted' ? 'accepted' : 'rejected';
        actionButtons = `<span class="badge-status ${badgeClass}"><i class="bi bi-check2"></i> ${req.my_response}</span>`;
      }

      const emergencyClass = (req.emergency_level || 'medium').toLowerCase();

      return `
        <tr>
          <td><span class="fw-bold">#REQ-${req.id}</span></td>
          <td>
            <div class="fw-bold">${req.patient_name}</div>
            <small class="text-muted"><i class="bi bi-geo-alt"></i> ${req.hospital_name}</small>
          </td>
          <td><span class="blood-group-badge" style="width: 32px; height: 32px; font-size: 0.85rem;">${req.blood_group}</span></td>
          <td><span class="fw-bold">${req.units_required}</span> unit(s)</td>
          <td><span class="badge-status ${emergencyClass}">${req.emergency_level}</span></td>
          <td>${req.required_date || 'ASAP'}</td>
          <td class="text-end">${actionButtons}</td>
        </tr>
      `;
    }).join('');
  },

  // Open modal to confirm Accept or Reject
  openRespondModal(requestId, status, patientName, hospitalName) {
    const modalEl = document.getElementById('respondModal');
    if (!modalEl) {
      // Direct action if no modal element
      if (confirm(`Are you sure you want to ${status.toLowerCase()} this blood request for ${patientName}?`)) {
        this.submitResponse(requestId, status, '');
      }
      return;
    }

    document.getElementById('modal-request-id').value = requestId;
    document.getElementById('modal-response-status').value = status;
    document.getElementById('modal-patient-name').textContent = patientName;
    document.getElementById('modal-hospital-name').textContent = hospitalName;

    const actionText = document.getElementById('modal-action-text');
    if (actionText) actionText.textContent = status;

    const modal = new bootstrap.Modal(modalEl);
    modal.show();
  },

  // Submit response
  async submitResponse(requestId, responseStatus, responseMessage) {
    try {
      const res = await window.api.post('/responses', {
        request_id: requestId,
        response_status: responseStatus,
        response_message: responseMessage
      });

      if (res.success) {
        window.api.showToast(`Request marked as ${responseStatus}. Requester has been notified.`, 'success');
        // Close modal
        const modalEl = document.getElementById('respondModal');
        if (modalEl) {
          const modal = bootstrap.Modal.getInstance(modalEl);
          if (modal) modal.hide();
        }
        // Refresh matching requests
        if (document.getElementById('card-matching-count')) {
          this.loadDashboard();
        } else if (typeof window.loadRequestsPage === 'function') {
          window.loadRequestsPage();
        }
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to submit response.', 'error');
    }
  },

  // Load donor profile
  async loadProfile() {
    try {
      const res = await window.api.get('/auth/profile');
      if (res.success && res.data) {
        const u = res.data;
        const d = res.data.donor || {};

        const setVal = (id, val) => {
          const el = document.getElementById(id);
          if (el) el.value = val || '';
        };

        setVal('profile-full-name', u.full_name);
        setVal('profile-email', u.email);
        setVal('profile-phone', u.phone);
        setVal('profile-city', u.city);
        setVal('profile-area', d.area);
        setVal('profile-age', d.age);
        setVal('profile-blood-group', d.blood_group);
        setVal('profile-gender', d.gender);

        const consentCheck = document.getElementById('profile-consent');
        if (consentCheck) consentCheck.checked = Boolean(d.contact_consent);

        const verifBadge = document.getElementById('profile-verification-badge');
        if (verifBadge) {
          verifBadge.textContent = d.verification_status || 'Pending';
          verifBadge.className = `badge-status ${(d.verification_status || 'pending').toLowerCase()}`;
        }

        // Avatar card elements
        const avName = document.getElementById('avatar-name');
        const avEmail = document.getElementById('avatar-email');
        const avBlood = document.getElementById('avatar-blood-badge');
        const avVerify = document.getElementById('avatar-verify-badge');
        const avSwitch = document.getElementById('profile-availability-switch');

        if (avName) avName.textContent = u.full_name || 'Donor Profile';
        if (avEmail) avEmail.textContent = u.email || '';
        if (avBlood) avBlood.textContent = d.blood_group || '—';
        if (avVerify) {
          avVerify.textContent = d.verification_status || 'Pending';
          avVerify.className = `badge-status ${(d.verification_status || 'pending').toLowerCase()}`;
        }
        if (avSwitch) avSwitch.checked = Boolean(d.availability_status);
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to load profile.', 'error');
    }
  },

  // Update donor profile
  async updateProfile(formData) {
    const user = window.api.getCurrentUser();
    if (!user || !user.donor_id) return;

    try {
      const res = await window.api.put(`/donors/${user.donor_id}`, formData);
      if (res.success) {
        window.api.showToast('Profile updated successfully!', 'success');
        // Update stored user details
        user.full_name = formData.full_name || user.full_name;
        user.city = formData.city || user.city;
        window.api.setCurrentUser(user);
        this.loadProfile();
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to update profile.', 'error');
    }
  },

  // Change password
  async changePassword(currentPassword, newPassword) {
    try {
      const res = await window.api.put('/auth/change-password', {
        current_password: currentPassword,
        new_password: newPassword
      });
      if (res.success) {
        window.api.showToast('Password changed successfully!', 'success');
        return true;
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to change password.', 'error');
      return false;
    }
  },

  // Load history
  async loadHistory() {
    try {
      const res = await window.api.get('/donors/history');
      if (res.success && res.data) {
        const { responses, donations } = res.data;

        // Render completed donations
        const donTbody = document.getElementById('donations-table-body');
        if (donTbody) {
          if (!donations || donations.length === 0) {
            donTbody.innerHTML = `
              <tr><td colspan="6" class="text-center py-4 text-muted">
                <i class="bi bi-award fs-3 d-block mb-2"></i>
                No confirmed donations recorded yet. When you complete a donation and it is verified, it will appear here.
              </td></tr>`;
          } else {
            donTbody.innerHTML = donations.map(d => `
              <tr>
                <td><span class="fw-bold">#DON-${d.id}</span></td>
                <td>${d.patient_name || 'N/A'}</td>
                <td><i class="bi bi-hospital"></i> ${d.hospital_name}</td>
                <td><span class="fw-bold text-success">${d.units_donated} unit(s)</span></td>
                <td>${d.donation_date}</td>
                <td><span class="badge-status completed"><i class="bi bi-shield-check"></i> Verified</span></td>
              </tr>
            `).join('');
          }
        }

        // Render response history
        const respTbody = document.getElementById('responses-table-body');
        if (respTbody) {
          if (!responses || responses.length === 0) {
            respTbody.innerHTML = `
              <tr><td colspan="6" class="text-center py-4 text-muted">No request response history yet.</td></tr>`;
          } else {
            respTbody.innerHTML = responses.map(r => {
              const req = r.request || {};
              const stClass = r.response_status === 'Accepted' ? 'accepted' : 'rejected';
              return `
                <tr>
                  <td><span class="fw-bold">#REQ-${r.request_id}</span></td>
                  <td>${req.patient_name || 'Patient'}</td>
                  <td>${req.hospital_name || 'Hospital'}</td>
                  <td><span class="badge-status ${stClass}">${r.response_status}</span></td>
                  <td><small class="text-muted">${r.response_message || '—'}</small></td>
                  <td>${new Date(r.responded_at).toLocaleDateString()}</td>
                </tr>
              `;
            }).join('');
          }
        }
      }
    } catch (err) {
      window.api.showToast(err.message || 'Failed to load history.', 'error');
    }
  }
};

window.DonorApp = DonorApp;
