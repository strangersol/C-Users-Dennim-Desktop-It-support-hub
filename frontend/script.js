let translations = {};
let currentLang = localStorage.getItem('language') || 'ru';

document.addEventListener('DOMContentLoaded', function() {
    initializeLanguage();
    setupEventListeners();
    loadTranslations();
});

function initializeLanguage() {
    const savedLang = localStorage.getItem('language') || 'ru';
    setLanguage(savedLang);
}

function setLanguage(lang) {
    currentLang = lang;
    localStorage.setItem('language', lang);
    updateLanguageButtons();
    loadTranslations();
    updatePageLanguage();
}

function updateLanguageButtons() {
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.lang === currentLang) {
            btn.classList.add('active');
            btn.style.background = '#4472C4';
            btn.style.color = 'white';
        } else {
            btn.style.background = 'white';
            btn.style.color = '#333';
        }
    });
}

function loadTranslations() {
    fetch(`/api/translations/${currentLang}`)
        .then(response => response.json())
        .then(data => {
            translations = data;
            updatePageLanguage();
        })
        .catch(error => console.error('Error loading translations:', error));
}

function updatePageLanguage() {
    document.querySelectorAll('[data-i18n]').forEach(element => {
        const key = element.dataset.i18n;
        const value = getNestedTranslation(key);
        if (value) {
            element.textContent = value;
        }
    });

    document.querySelectorAll('[data-i18n-placeholder]').forEach(element => {
        const key = element.dataset.i18nPlaceholder;
        const value = getNestedTranslation(key);
        if (value) {
            element.placeholder = value;
        }
    });
}

function getNestedTranslation(key) {
    const keys = key.split('.');
    let value = translations;
    for (let k of keys) {
        if (value && typeof value === 'object' && k in value) {
            value = value[k];
        } else {
            return null;
        }
    }
    return value;
}

function t(key) {
    return getNestedTranslation(key) || key;
}

function setupEventListeners() {
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            setLanguage(this.dataset.lang);
        });
    });

    const form = document.getElementById('ticketForm');
    if (form) {
        form.addEventListener('submit', handleFormSubmit);
        form.addEventListener('reset', clearErrors);
    }

    const photoInput = document.getElementById('photo');
    if (photoInput) {
        photoInput.addEventListener('change', handleFileSelect);
        
        const fileUpload = photoInput.closest('.file-upload');
        if (fileUpload) {
            fileUpload.addEventListener('dragover', e => {
                e.preventDefault();
                fileUpload.style.borderColor = '#764ba2';
                fileUpload.style.background = '#f0f2ff';
            });

            fileUpload.addEventListener('dragleave', e => {
                e.preventDefault();
                fileUpload.style.borderColor = '#4472C4';
                fileUpload.style.background = '#f8f9ff';
            });

            fileUpload.addEventListener('drop', e => {
                e.preventDefault();
                fileUpload.style.borderColor = '#4472C4';
                fileUpload.style.background = '#f8f9ff';
                photoInput.files = e.dataTransfer.files;
                handleFileSelect();
            });

            fileUpload.addEventListener('click', () => photoInput.click());
        }
    }
}

function handleFileSelect() {
    const input = document.getElementById('photo');
    const fileInfo = document.getElementById('fileInfo');
    
    if (input.files.length > 0) {
        const file = input.files[0];
        const maxSize = 5 * 1024 * 1024;

        if (file.size > maxSize) {
            fileInfo.textContent = 'File size exceeds 5MB limit';
            input.value = '';
            return;
        }

        fileInfo.textContent = `✓ ${file.name} (${(file.size / 1024).toFixed(2)} KB)`;
    } else {
        fileInfo.textContent = '';
    }
}

function clearErrors() {
    document.getElementById('successMessage').style.display = 'none';
    document.getElementById('errorMessage').style.display = 'none';
}

function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

function validateForm() {
    let isValid = true;
    clearErrors();

    const email = document.getElementById('email').value.trim();
    const phone = document.getElementById('phone').value.trim();
    const description = document.getElementById('description').value.trim();

    if (!email || !validateEmail(email)) {
        isValid = false;
    }

    if (!phone) {
        isValid = false;
    }

    if (!description) {
        isValid = false;
    }

    return isValid;
}

async function handleFormSubmit(e) {
    e.preventDefault();

    if (!validateForm()) {
        const errorMessage = document.getElementById('errorMessage');
        const errorText = document.getElementById('errorText');
        errorText.textContent = t('messages.validation_error');
        errorMessage.style.display = 'flex';
        return;
    }

    const loadingState = document.getElementById('loadingState');
    const form = document.getElementById('ticketForm');
    loadingState.style.display = 'flex';
    form.style.opacity = '0.6';
    form.style.pointerEvents = 'none';

    try {
        const formData = new FormData(form);
        const response = await fetch('/api/ticket', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        loadingState.style.display = 'none';
        form.style.opacity = '1';
        form.style.pointerEvents = 'auto';

        if (response.ok) {
            const successMessage = document.getElementById('successMessage');
            const successText = document.getElementById('successText');
            successText.textContent = data.message;
            successMessage.style.display = 'flex';

            form.reset();
            document.getElementById('fileInfo').textContent = '';

            setTimeout(() => {
                successMessage.scrollIntoView({ behavior: 'smooth' });
            }, 100);
        } else {
            const errorMessage = document.getElementById('errorMessage');
            const errorText = document.getElementById('errorText');
            errorText.textContent = data.message || t('messages.error');
            errorMessage.style.display = 'flex';
        }
    } catch (error) {
        console.error('Error:', error);
        loadingState.style.display = 'none';
        form.style.opacity = '1';
        form.style.pointerEvents = 'auto';

        const errorMessage = document.getElementById('errorMessage');
        const errorText = document.getElementById('errorText');
        errorText.textContent = t('messages.error');
        errorMessage.style.display = 'flex';
    }
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString(currentLang) + ' ' + date.toLocaleTimeString(currentLang);
}