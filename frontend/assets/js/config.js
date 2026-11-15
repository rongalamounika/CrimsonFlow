/**
 * CRIMSONFLOW – CLIENT CONFIGURATION & CONSTANTS
 * Tagline: Every Drop Counts, Every Life Matters.
 */

const isLocalBackend = (window.location.port === '5000' || (window.location.protocol === 'http:' && window.location.host.includes(':5000')));

const CONFIG = {
  // Dynamically points to /api if served by Flask directly, or http://127.0.0.1:5000/api for Live Server
  API_BASE_URL: isLocalBackend ? `${window.location.origin}/api` : 'http://127.0.0.1:5000/api',

  // Local storage keys
  TOKEN_KEY: 'crimsonflow_token',
  USER_KEY: 'crimsonflow_user',

  // Red Blood Cell Compatibility Reference
  COMPATIBILITY_RECEIVE: {
    'O-': ['O-'],
    'O+': ['O+', 'O-'],
    'A-': ['A-', 'O-'],
    'A+': ['A+', 'A-', 'O+', 'O-'],
    'B-': ['B-', 'O-'],
    'B+': ['B+', 'B-', 'O+', 'O-'],
    'AB-': ['AB-', 'A-', 'B-', 'O-'],
    'AB+': ['AB+', 'AB-', 'A+', 'A-', 'B+', 'B-', 'O+', 'O-']
  },

  COMPATIBILITY_GIVE: {
    'O-': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'],
    'O+': ['O+', 'A+', 'B+', 'AB+'],
    'A-': ['A-', 'A+', 'AB-', 'AB+'],
    'A+': ['A+', 'AB+'],
    'B-': ['B-', 'B+', 'AB-', 'AB+'],
    'B+': ['B+', 'AB+'],
    'AB-': ['AB-', 'AB+'],
    'AB+': ['AB+']
  },

  BLOOD_GROUPS: ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
  EMERGENCY_LEVELS: ['Low', 'Medium', 'High', 'Critical']
};

window.CONFIG = CONFIG;
