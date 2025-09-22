document.addEventListener('DOMContentLoaded', function() {
    const copyAllBtn = document.getElementById('copy-all-btn');
    const copyCsvBtn = document.getElementById('copy-csv-btn');
    const tagsText = document.getElementById('tags-text');
    const tagsCsv = document.getElementById('tags-csv');
    const toast = document.getElementById('toast');
    const tags = document.querySelectorAll('.tag');

    // Copy all tags functionality
    copyAllBtn.addEventListener('click', function() {
        copyToClipboard(tagsText.value);
        showToast('Getty-Tags in Zwischenablage kopiert!');
    });

    // Copy CSV functionality
    if (copyCsvBtn && tagsCsv) {
        copyCsvBtn.addEventListener('click', function() {
            copyToClipboard(tagsCsv.value);
            showToast('CSV-Tags in Zwischenablage kopiert!');
        });
    }

    // Individual tag click functionality
    tags.forEach(tag => {
        tag.addEventListener('click', function() {
            const tagText = this.getAttribute('data-tag');
            copyToClipboard(tagText);
            showToast(`"${tagText}" in Zwischenablage kopiert!`);

            // Visual feedback
            this.style.transform = 'scale(1.1)';
            setTimeout(() => {
                this.style.transform = '';
            }, 200);
        });
    });

    // Copy to clipboard function
    async function copyToClipboard(text) {
        try {
            if (navigator.clipboard && window.isSecureContext) {
                // Moderne Browser mit Clipboard API
                await navigator.clipboard.writeText(text);
            } else {
                // Fallback für ältere Browser
                const textArea = document.createElement('textarea');
                textArea.value = text;
                textArea.style.position = 'fixed';
                textArea.style.left = '-999999px';
                textArea.style.top = '-999999px';
                document.body.appendChild(textArea);
                textArea.focus();
                textArea.select();

                try {
                    document.execCommand('copy');
                } catch (err) {
                    console.error('Fallback copy failed:', err);
                }

                document.body.removeChild(textArea);
            }
        } catch (err) {
            console.error('Copy failed:', err);
            // Fallback: Select the text area content
            tagsText.select();
            tagsText.setSelectionRange(0, 99999); // For mobile devices
        }
    }

    // Show toast notification
    function showToast(message) {
        const toastSpan = toast.querySelector('span');
        toastSpan.textContent = message;
        toast.classList.add('show');

        setTimeout(() => {
            toast.classList.remove('show');
        }, 3000);
    }

    // Text area click to select all
    tagsText.addEventListener('click', function() {
        this.select();
    });

    if (tagsCsv) {
        tagsCsv.addEventListener('click', function() {
            this.select();
        });
    }

    // Keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + C on tags text area
        if ((e.ctrlKey || e.metaKey) && e.key === 'c' && document.activeElement === tagsText) {
            copyToClipboard(tagsText.value);
            showToast('Tags in Zwischenablage kopiert!');
        }

        // Ctrl/Cmd + A on tags text area
        if ((e.ctrlKey || e.metaKey) && e.key === 'a' && document.activeElement === tagsText) {
            e.preventDefault();
            tagsText.select();
        }
    });

    // Animationen beim Laden
    setTimeout(() => {
        document.querySelector('header').style.opacity = '1';
        document.querySelector('header').style.transform = 'translateY(0)';
    }, 100);

    setTimeout(() => {
        document.querySelector('.result-section').style.opacity = '1';
        document.querySelector('.result-section').style.transform = 'translateY(0)';
    }, 300);

    // Tag Hover Effekte
    tags.forEach((tag, index) => {
        setTimeout(() => {
            tag.style.opacity = '1';
            tag.style.transform = 'translateY(0)';
        }, 500 + (index * 100));
    });

    // Image lazy loading effect
    const image = document.querySelector('.analyzed-image');
    if (image) {
        image.addEventListener('load', function() {
            this.style.opacity = '1';
        });
        image.style.opacity = '1';
        image.style.transition = 'opacity 0.5s ease';
    }
});

// Initiale Styles für Animationen
document.addEventListener('DOMContentLoaded', function() {
    const elements = ['header', '.result-section'];
    elements.forEach(selector => {
        const element = document.querySelector(selector);
        if (element) {
            element.style.opacity = '0';
            element.style.transform = 'translateY(20px)';
            element.style.transition = 'all 0.6s ease';
        }
    });

    // Tags initial styles
    const tags = document.querySelectorAll('.tag');
    tags.forEach(tag => {
        tag.style.opacity = '0';
        tag.style.transform = 'translateY(10px)';
        tag.style.transition = 'all 0.3s ease';
    });
});