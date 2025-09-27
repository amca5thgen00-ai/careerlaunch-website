// Enhanced JavaScript for CareerLaunch app
class CareerApp {
  constructor() {
    this.user = this.getUser();
    this.init();
  }

  init() {
    this.setupProfileDropdown();
    this.setupEventListeners();
    this.checkAuth();
  }

  getUser() {
    const userData = localStorage.getItem('career_user');
    return userData ? JSON.parse(userData) : null;
  }

  checkAuth() {
    if (!this.user?.email) {
      window.location.href = '/';
      return;
    }
    this.updateProfileInfo();
  }

  updateProfileInfo() {
    const profileEmail = document.getElementById('profileEmail');
    const resumeEmail = document.getElementById('resumeEmail');
    const resumeLink = document.getElementById('resumeLink');
    
    if (profileEmail) profileEmail.textContent = this.user.email;
    if (resumeEmail) resumeEmail.value = this.user.email;
    if (resumeLink) resumeLink.href = '/get_resume/' + encodeURIComponent(this.user.email);
  }

  setupProfileDropdown() {
    const toggle = document.getElementById('profileToggle');
    const dropdown = document.getElementById('profileDropdown');
    
    if (!toggle || !dropdown) return;

    toggle.addEventListener('click', (e) => {
      e.stopPropagation();
      dropdown.classList.toggle('show');
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', (e) => {
      if (!toggle.contains(e.target) && !dropdown.contains(e.target)) {
        dropdown.classList.remove('show');
      }
    });

    // Setup resume form
    this.setupResumeForm();
    
    // Setup logout
    const logoutLink = document.getElementById('logoutLink');
    if (logoutLink) {
      logoutLink.addEventListener('click', (e) => {
        e.preventDefault();
        this.logout();
      });
    }
  }

  setupResumeForm() {
    const form = document.getElementById('resumeForm');
    if (!form) return;

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      await this.uploadResume(form);
    });

    // File input change handler
    const fileInput = form.querySelector('input[type="file"]');
    if (fileInput) {
      fileInput.addEventListener('change', (e) => {
        this.handleFileSelection(e.target);
      });
    }
  }

  handleFileSelection(input) {
    const file = input.files[0];
    if (!file) return;

    // Validate file type
    const allowedTypes = ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
    if (!allowedTypes.includes(file.type)) {
      alert('Please select a PDF or Word document.');
      input.value = '';
      return;
    }

    // Validate file size (5MB limit)
    if (file.size > 5 * 1024 * 1024) {
      alert('File size must be less than 5MB.');
      input.value = '';
      return;
    }

    // Update status
    this.updateResumeStatus(`Selected: ${file.name}`);
  }

  updateResumeStatus(message) {
    const statusEl = document.querySelector('.resume-status');
    if (statusEl) {
      statusEl.textContent = message;
    }
  }

  async uploadResume(form) {
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;
    
    try {
      submitBtn.textContent = 'Uploading...';
      submitBtn.disabled = true;

      const formData = new FormData(form);
      const response = await fetch('/upload_resume', {
        method: 'POST',
        body: formData
      });

      const result = await response.json();

      if (response.ok) {
        this.updateResumeStatus('Resume uploaded successfully!');
        this.showNotification('Resume uploaded successfully!', 'success');
        
        // Update resume link
        const resumeLink = document.getElementById('resumeLink');
        if (resumeLink) {
          resumeLink.href = '/get_resume/' + encodeURIComponent(this.user.email);
        }
      } else {
        throw new Error(result.error || 'Upload failed');
      }
    } catch (error) {
      this.showNotification('Upload failed: ' + error.message, 'error');
      this.updateResumeStatus('Upload failed');
    } finally {
      submitBtn.textContent = originalText;
      submitBtn.disabled = false;
    }
  }

  setupEventListeners() {
    // Global event listeners
    document.addEventListener('DOMContentLoaded', () => {
      this.addLoadingStates();
      this.setupAnimations();
    });
  }

  addLoadingStates() {
    // Add loading states to buttons
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(btn => {
      btn.addEventListener('click', function() {
        if (!this.disabled) {
          this.classList.add('loading');
          setTimeout(() => this.classList.remove('loading'), 1000);
        }
      });
    });
  }

  setupAnimations() {
    // Add entrance animations to cards
    const cards = document.querySelectorAll('.card, .job-card, .category-card');
    cards.forEach((card, index) => {
      card.style.opacity = '0';
      card.style.transform = 'translateY(20px)';
      
      setTimeout(() => {
        card.style.transition = 'all 0.4s ease-out';
        card.style.opacity = '1';
        card.style.transform = 'translateY(0)';
      }, index * 100);
    });
  }

  showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
      <div class="notification-content">
        <span class="notification-message">${message}</span>
        <button class="notification-close">&times;</button>
      </div>
    `;

    // Add styles
    notification.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      background: ${type === 'success' ? '#4caf50' : type === 'error' ? '#f44336' : '#2196f3'};
      color: white;
      padding: 16px 20px;
      border-radius: 8px;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
      z-index: 10000;
      max-width: 400px;
      animation: slideInRight 0.3s ease-out;
    `;

    // Add to page
    document.body.appendChild(notification);

    // Close button handler
    const closeBtn = notification.querySelector('.notification-close');
    closeBtn.addEventListener('click', () => {
      notification.style.animation = 'slideOutRight 0.3s ease-in';
      setTimeout(() => notification.remove(), 300);
    });

    // Auto remove after 5 seconds
    setTimeout(() => {
      if (notification.parentNode) {
        notification.style.animation = 'slideOutRight 0.3s ease-in';
        setTimeout(() => notification.remove(), 300);
      }
    }, 5000);
  }

  logout() {
    localStorage.removeItem('career_user');
    this.showNotification('Logged out successfully', 'success');
    setTimeout(() => {
      window.location.href = '/';
    }, 1000);
  }
}

// Job search functionality
class JobSearch {
  constructor() {
    this.jobs = [];
    this.filteredJobs = [];
    this.init();
  }

  init() {
    this.loadJobs();
    this.setupSearch();
  }

  async loadJobs() {
    try {
      const response = await fetch('/api/jobs');
      this.jobs = await response.json();
      this.filteredJobs = [...this.jobs];
      this.renderJobs();
    } catch (error) {
      console.error('Failed to load jobs:', error);
    }
  }

  setupSearch() {
    const searchInput = document.getElementById('search');
    const searchBtn = document.getElementById('searchBtn');

    if (searchInput) {
      searchInput.addEventListener('input', () => this.filterJobs());
    }

    if (searchBtn) {
      searchBtn.addEventListener('click', () => this.filterJobs());
    }
  }

  filterJobs() {
    const searchInput = document.getElementById('search');
    const query = searchInput?.value?.toLowerCase() || '';
    
    this.filteredJobs = this.jobs.filter(job => {
      const searchText = `${job.title} ${job.company} ${job.description} ${job.location}`.toLowerCase();
      return searchText.includes(query);
    });

    this.renderJobs();
  }

  renderJobs() {
    const container = document.getElementById('jobsGrid');
    if (!container) return;

    if (this.filteredJobs.length === 0) {
      container.innerHTML = `
        <div class="card">
          <div style="text-align: center; padding: 40px;">
            <h3>No jobs found</h3>
            <p class="muted">Try adjusting your search criteria</p>
          </div>
        </div>
      `;
      return;
    }

    container.innerHTML = this.filteredJobs.map(job => this.createJobCard(job)).join('');
  }

  createJobCard(job) {
    const skillsHtml = this.extractSkills(job.description);
    
    return `
      <div class="job-card" onclick="apply(${job.id})">
        <div class="job-title">${this.escapeHtml(job.title)}</div>
        <div class="job-meta">
          <span>${this.escapeHtml(job.company)}</span>
          <span>•</span>
          <span>${this.escapeHtml(job.location)}</span>
          <span>•</span>
          <span>${job.experience} yrs</span>
        </div>
        <div class="job-description">
          ${this.escapeHtml(job.description?.replace(/Skills:.*$/i, '') || '')}
        </div>
        ${skillsHtml}
        <div class="job-actions">
          <button class="btn" onclick="event.stopPropagation(); apply(${job.id})">Apply</button>
          <button class="btn-outline" onclick="event.stopPropagation(); recommend(${job.id})">Recommend</button>
        </div>
      </div>
    `;
  }

  extractSkills(description) {
    if (!description?.toLowerCase().includes('skills:')) return '';
    
    const parts = description.split(/skills:/i);
    const skills = parts[1]?.trim();
    
    if (!skills) return '';
    
    return `
      <div class="job-skills">
        <strong>Skills:</strong> ${this.escapeHtml(skills)}
      </div>
    `;
  }

  escapeHtml(text) {
    if (!text) return '';
    return String(text)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }
}

// Global functions
function apply(jobId) {
  window.location.href = `/apply?job_id=${jobId}`;
}

async function recommend(jobId) {
  try {
    const response = await fetch(`/api/recommend/${jobId}`);
    const data = await response.json();
    
    if (!data.candidates || data.candidates.length === 0) {
      alert('No candidates found for this job.');
      return;
    }
    
    const candidatesList = data.candidates
      .map(c => `${c.name} (Score: ${c.score})`)
      .join('\n');
    
    alert(`Top candidates for this job:\n\n${candidatesList}`);
  } catch (error) {
    console.error('Failed to get recommendations:', error);
    alert('Failed to get recommendations.');
  }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
  new CareerApp();
  
  // Initialize job search if on jobs page
  if (document.getElementById('jobsGrid')) {
    new JobSearch();
  }
});

// Add CSS animations for notifications
const style = document.createElement('style');
style.textContent = `
  @keyframes slideInRight {
    from {
      transform: translateX(100%);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }
  
  @keyframes slideOutRight {
    from {
      transform: translateX(0);
      opacity: 1;
    }
    to {
      transform: translateX(100%);
      opacity: 0;
    }
  }
  
  .notification-content {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  
  .notification-close {
    background: none;
    border: none;
    color: white;
    font-size: 20px;
    cursor: pointer;
    padding: 0;
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  
  .notification-close:hover {
    opacity: 0.8;
  }
`;
document.head.appendChild(style);

