/**
 * CRIMSONFLOW – CHART.JS DASHBOARD VISUALIZATIONS
 */

const DashboardCharts = {
  bloodGroupChart: null,
  statusChart: null,
  requestsChart: null,
  donorsChart: null,

  init(chartsData) {
    if (!chartsData || !window.Chart) return;

    // Palette
    const crimsonPalette = [
      '#DC143C', '#E63946', '#FF4D6D', '#C9184A',
      '#A30F2D', '#800F2F', '#590D22', '#FF758F'
    ];
    const statusPalette = [
      '#F59E0B', // Pending - Amber
      '#10B981', // Accepted - Green
      '#3B82F6', // In Progress - Blue
      '#059669', // Completed - Emerald
      '#EF4444'  // Cancelled - Red
    ];

    // 1. Blood Group Distribution Chart (Doughnut)
    const bgCtx = document.getElementById('bloodGroupChart')?.getContext('2d');
    if (bgCtx && chartsData.blood_groups) {
      if (this.bloodGroupChart) this.bloodGroupChart.destroy();
      this.bloodGroupChart = new Chart(bgCtx, {
        type: 'doughnut',
        data: {
          labels: chartsData.blood_groups.labels,
          datasets: [{
            data: chartsData.blood_groups.data,
            backgroundColor: crimsonPalette,
            borderWidth: 2,
            borderColor: '#FFFFFF',
            hoverOffset: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'bottom',
              labels: { boxWidth: 12, font: { family: 'Inter', size: 11 } }
            }
          },
          cutout: '65%'
        }
      });
    }

    // 2. Request Status Distribution Chart (Pie/Doughnut)
    const statusCtx = document.getElementById('statusChart')?.getContext('2d');
    if (statusCtx && chartsData.request_status) {
      if (this.statusChart) this.statusChart.destroy();
      this.statusChart = new Chart(statusCtx, {
        type: 'pie',
        data: {
          labels: chartsData.request_status.labels,
          datasets: [{
            data: chartsData.request_status.data,
            backgroundColor: statusPalette,
            borderWidth: 2,
            borderColor: '#FFFFFF',
            hoverOffset: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'bottom',
              labels: { boxWidth: 12, font: { family: 'Inter', size: 11 } }
            }
          }
        }
      });
    }

    // 3. Monthly Blood Requests Chart (Bar)
    const reqCtx = document.getElementById('requestsChart')?.getContext('2d');
    if (reqCtx && chartsData.monthly_trends) {
      if (this.requestsChart) this.requestsChart.destroy();
      this.requestsChart = new Chart(reqCtx, {
        type: 'bar',
        data: {
          labels: chartsData.monthly_trends.labels,
          datasets: [{
            label: 'Blood Requests',
            data: chartsData.monthly_trends.requests,
            backgroundColor: 'rgba(220, 20, 60, 0.85)',
            borderColor: '#DC143C',
            borderWidth: 1,
            borderRadius: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false }
          },
          scales: {
            y: {
              beginAtZero: true,
              ticks: { precision: 0 }
            }
          }
        }
      });
    }

    // 4. Donor Registrations Trend Chart (Line)
    const donorCtx = document.getElementById('donorsChart')?.getContext('2d');
    if (donorCtx && chartsData.monthly_trends) {
      if (this.donorsChart) this.donorsChart.destroy();
      this.donorsChart = new Chart(donorCtx, {
        type: 'line',
        data: {
          labels: chartsData.monthly_trends.labels,
          datasets: [{
            label: 'New Donors',
            data: chartsData.monthly_trends.donors,
            borderColor: '#2563EB',
            backgroundColor: 'rgba(37, 99, 235, 0.1)',
            fill: true,
            tension: 0.35,
            pointBackgroundColor: '#2563EB',
            pointRadius: 4
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false }
          },
          scales: {
            y: {
              beginAtZero: true,
              ticks: { precision: 0 }
            }
          }
        }
      });
    }
  }
};

window.DashboardCharts = DashboardCharts;
