/**
 * CRIMSONFLOW – CLIENT CONFIGURATION & CONSTANTS
 * Tagline: Every Drop Counts, Every Life Matters.
 */

// Determine the correct API base URL for all environments:
//   1. Flask dev server (port 5000)   → /api  (same-origin)
//   2. Vercel / production deployment → /api  (same-origin, Flask runs as serverless)
//   3. VS Code Live Server (port 5500/5501/etc) without Flask → http://127.0.0.1:5000/api
function getApiBaseUrl() {
  const { protocol, hostname, port, host } = window.location;

  // Running on a real domain or Vercel deployment (not localhost/127.0.0.1)
  const isProduction = hostname !== 'localhost' && hostname !== '127.0.0.1' && !hostname.startsWith('192.168.');
  if (isProduction) {
    // Same-origin: Flask serverless function handles /api/*
    return `${protocol}//${host}/api`;
  }

  // Flask dev server on port 5000 → same-origin
  if (port === '5000') {
    return `${protocol}//${host}/api`;
  }

  // VS Code Live Server or any other local port → proxy to Flask on 5000
  return 'http://127.0.0.1:5000/api';
}

const CONFIG = {
  API_BASE_URL: getApiBaseUrl(),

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
