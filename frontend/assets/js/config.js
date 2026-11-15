/**
 * CRIMSONFLOW – CLIENT CONFIGURATION & CONSTANTS
 * Tagline: Every Drop Counts, Every Life Matters.
 */

// Determine the correct API base URL for all environments:
//   1. Flask dev server (port 5000)   → /api (same-origin)
//   2. Vercel / Production deployment → /api (same-origin, routed to Vercel serverless function)
//   3. VS Code Live Server            → http://127.0.0.1:5000/api
function getApiBaseUrl() {
  const { hostname, port, origin, protocol } = window.location;

  // file:// protocol (opened directly from disk)
  if (protocol === 'file:') {
    return 'http://127.0.0.1:5000/api';
  }

  // Local Live Server (port 5500, 3000, etc.) connecting to Flask on port 5000
  if ((hostname === 'localhost' || hostname === '127.0.0.1') && port && port !== '5000') {
    return 'http://127.0.0.1:5000/api';
  }

  // Same-origin API on Flask :5000, Vercel, or any custom domain
  return `${origin}/api`;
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
