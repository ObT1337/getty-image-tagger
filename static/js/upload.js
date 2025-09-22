document.addEventListener('DOMContentLoaded', function() {
    const fileInput = document.getElementById('file');
    const fileLabel = document.querySelector('.file-input-label');
    const uploadBtn = document.querySelector('.upload-btn');
    const previewContainer = document.getElementById('preview');
    const previewImage = document.getElementById('preview-image');
    const form = document.querySelector('.upload-form');

    // File input change handler
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop handlers
    fileLabel.addEventListener('dragover', handleDragOver);
    fileLabel.addEventListener('dragleave', handleDragLeave);
    fileLabel.addEventListener('drop', handleDrop);

    // Form submit handler
    form.addEventListener('submit', handleFormSubmit);

    function handleFileSelect(e) {
        const file = e.target.files[0];
        if (file) {
            displayFile(file);
            enableUploadButton();
        }
    }

    function handleDragOver(e) {
        e.preventDefault();
        fileLabel.style.borderColor = '#764ba2';
        fileLabel.style.background = '#f0f2ff';
    }

    function handleDragLeave(e) {
        e.preventDefault();
        fileLabel.style.borderColor = '#667eea';
        fileLabel.style.background = '#f8f9ff';
    }

    function handleDrop(e) {
        e.preventDefault();
        handleDragLeave(e);
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            const file = files[0];
            if (isValidImageFile(file)) {
                fileInput.files = files;
                displayFile(file);
                enableUploadButton();
            } else {
                alert('Bitte wählen Sie eine gültige Bilddatei aus (PNG, JPG, JPEG, GIF, BMP, WEBP).');
            }
        }
    }

    function handleFormSubmit(e) {
        // Zeige Loading-Overlay
        const loadingDiv = document.createElement('div');
        loadingDiv.className = 'loading-overlay';
        loadingDiv.innerHTML = `
            <div class="loading-spinner">
                <i class="fas fa-spinner fa-spin"></i>
                <p>Analysiere Bild...</p>
            </div>
        `;
        document.body.appendChild(loadingDiv);
    }

    function displayFile(file) {
        const fileName = document.querySelector('.file-name');
        fileName.textContent = file.name;

        // Zeige Vorschau
        const reader = new FileReader();
        reader.onload = function(e) {
            previewImage.src = e.target.result;
            previewContainer.style.display = 'block';
        };
        reader.readAsDataURL(file);

        // Update Label Text
        const labelSpan = fileLabel.querySelector('span:first-of-type');
        labelSpan.textContent = 'Datei ausgewählt:';
    }

    function enableUploadButton() {
        uploadBtn.disabled = false;
    }

    function isValidImageFile(file) {
        const validTypes = ['image/png', 'image/jpg', 'image/jpeg', 'image/gif', 'image/bmp', 'image/webp'];
        return validTypes.includes(file.type);
    }

    // Animationen beim Laden
    setTimeout(() => {
        document.querySelector('header').style.opacity = '1';
        document.querySelector('header').style.transform = 'translateY(0)';
    }, 100);

    setTimeout(() => {
        document.querySelector('.upload-section').style.opacity = '1';
        document.querySelector('.upload-section').style.transform = 'translateY(0)';
    }, 300);

    setTimeout(() => {
        document.querySelector('.info-section').style.opacity = '1';
        document.querySelector('.info-section').style.transform = 'translateY(0)';
    }, 500);
});

// Initiale Styles für Animationen
document.addEventListener('DOMContentLoaded', function() {
    const elements = ['header', '.upload-section', '.info-section'];
    elements.forEach(selector => {
        const element = document.querySelector(selector);
        if (element) {
            element.style.opacity = '0';
            element.style.transform = 'translateY(20px)';
            element.style.transition = 'all 0.6s ease';
        }
    });
});