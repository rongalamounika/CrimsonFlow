/**
 * CRIMSONFLOW – FORM VALIDATION UTILITIES
 */

const Validation = {
  isValidEmail(email) {
    const re = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return re.test(String(email).toLowerCase());
  },

  isValidPhone(phone) {
    const cleaned = String(phone).replace(/[\s\-\(\)\+]/g, '');
    return cleaned.length >= 7 && cleaned.length <= 15;
  },

  isValidPassword(password) {
    return typeof password === 'string' && password.length >= 6;
  },

  isValidAge(age) {
    const num = parseInt(age, 10);
    return !isNaN(num) && num >= 18 && num <= 65;
  },

  showError(inputElement, message) {
    if (!inputElement) return;
    inputElement.classList.add('is-invalid');
    inputElement.classList.remove('is-valid');

    let feedback = inputElement.parentElement.querySelector('.invalid-feedback');
    if (!feedback) {
      feedback = document.createElement('div');
      feedback.className = 'invalid-feedback';
      inputElement.parentElement.appendChild(feedback);
    }
    feedback.textContent = message;
  },

  clearError(inputElement) {
    if (!inputElement) return;
    inputElement.classList.remove('is-invalid');
    inputElement.classList.add('is-valid');

    const feedback = inputElement.parentElement.querySelector('.invalid-feedback');
    if (feedback) feedback.textContent = '';
  },

  resetForm(formElement) {
    if (!formElement) return;
    formElement.reset();
    formElement.querySelectorAll('.is-invalid, .is-valid').forEach(el => {
      el.classList.remove('is-invalid', 'is-valid');
    });
  }
};

window.Validation = Validation;
