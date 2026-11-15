/**
 * CRIMSONFLOW – CLIENT CONFIGURATION & CONSTANTS
 * Tagline: Every Drop Counts, Every Life Matters.
 */

const CONFIG = {
  // Centralized backend API base URL
  API_BASE_URL: 'http://127.0.0.1:5000/api',

  // Local storage tokens and keys
  TOKEN_KEY: 'crimsonflow_token',
  USER_KEY: 'crimsonflow_user',

  // Red Blood Cell Compatibility Reference
  // Recipient can receive from:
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

  // Donor can give to:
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
