document.addEventListener('DOMContentLoaded', function () {
    // ======================
    // Smooth Scrolling & Active Nav Links
    // ======================

    // Smooth scroll for navigation links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            // Skip if it's a dropdown toggle or has data-bs-toggle attribute
            if (this.getAttribute('data-bs-toggle') || this.classList.contains('dropdown-toggle')) {
                return;
            }

            e.preventDefault();
            const targetId = this.getAttribute('href');
            const targetElement = document.querySelector(targetId);

            if (targetElement) {
                const navbarHeight = document.querySelector('.navbar').offsetHeight;
                const targetPosition = targetElement.getBoundingClientRect().top + window.pageYOffset - navbarHeight;

                window.scrollTo({
                    top: targetPosition,
                    behavior: 'smooth'
                });

                // Update URL without page reload
                if (history.pushState) {
                    history.pushState(null, null, targetId);
                }
            }
        });
    });

    // Highlight active nav link on scroll
    function highlightNavLink() {
        const sections = document.querySelectorAll('section');
        const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
        let currentSectionId = '';

        sections.forEach(section => {
            const sectionTop = section.offsetTop;
            const sectionHeight = section.clientHeight;
            const navbarHeight = document.querySelector('.navbar').offsetHeight;

            if (window.pageYOffset >= (sectionTop - navbarHeight - 50)) {
                currentSectionId = '#' + section.getAttribute('id');
            }
        });

        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === currentSectionId) {
                link.classList.add('active');
            }
        });
    }

    window.addEventListener('scroll', highlightNavLink);
    highlightNavLink(); // Run once on load to set initial active state

    // ======================
    // URL Analysis Functionality
    // ======================

    const analyzeUrlBtn = document.getElementById('analyzeUrlBtn');
    if (analyzeUrlBtn) {
        analyzeUrlBtn.addEventListener('click', async function (e) {
            e.preventDefault();
            const urlInput = document.getElementById('jobUrl');
            const url = urlInput.value.trim();
            const resultsDiv = document.getElementById('urlResults');

            // Clear previous results and errors
            resultsDiv.innerHTML = '';

            // Validate URL
            if (!url) {
                showAlert(resultsDiv, 'Please enter a job posting URL', 'danger');
                urlInput.focus();
                return;
            }

            // Validate URL format
            if (!isValidUrl(url)) {
                showAlert(resultsDiv, 'Please enter a valid URL (starting with http:// or https://)', 'danger');
                urlInput.focus();
                return;
            }

            // Show loading state
            const originalBtnText = analyzeUrlBtn.innerHTML;
            analyzeUrlBtn.disabled = true;
            analyzeUrlBtn.innerHTML = `
                <span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                Analyzing...
            `;

            try {
                const response = await fetch('/analyze-url', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ url: url })
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.error || 'Failed to analyze URL');
                }

                // Display results
                resultsDiv.innerHTML = `
                    <div class="card mt-3">
                        <div class="card-header ${data.prediction.includes('Fake') ? 'bg-danger' : 'bg-success'} text-white">
                            <h5 class="mb-0">${data.prediction}</h5>
                        </div>
                        <div class="card-body">
                            <h6>Analyzed Content Sample:</h6>
                            <div class="alert alert-light pre-scrollable mb-3">
                                ${data.sample_text}
                            </div>
                            <p class="text-muted small">
                                <i class="fas fa-info-circle me-2"></i>
                                Note: This is a simulated analysis. Real implementation would scrape the actual URL content.
                            </p>
                        </div>
                    </div>
                `;
            } catch (error) {
                showAlert(resultsDiv, error.message, 'danger');
                console.error('Error:', error);
            } finally {
                // Reset button
                analyzeUrlBtn.disabled = false;
                analyzeUrlBtn.innerHTML = originalBtnText;
            }
        });
    }

    // ======================
    // Helper Functions
    // ======================

    function isValidUrl(string) {
        try {
            new URL(string);
            return true;
        } catch (_) {
            return false;
        }
    }

    function showAlert(container, message, type) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        container.prepend(alertDiv);

        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            alertDiv.classList.remove('show');
            setTimeout(() => alertDiv.remove(), 150);
        }, 5000);
    }

    // ======================
    // Form Validation
    // ======================

    // Add basic validation to all forms
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', function (e) {
            const requiredFields = this.querySelectorAll('[required]');
            let isValid = true;

            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.classList.add('is-invalid');
                } else {
                    field.classList.remove('is-invalid');
                }
            });

            if (!isValid) {
                e.preventDefault();
                showAlert(this, 'Please fill in all required fields', 'danger');
            }
        });
    });

    // Clear validation on input
    document.querySelectorAll('input, textarea').forEach(input => {
        input.addEventListener('input', function () {
            this.classList.remove('is-invalid');
        });
    });

    // ======================
    // Mobile Menu Handling
    // ======================

    // Close mobile menu when clicking a nav link
    const navbarCollapse = document.querySelector('.navbar-collapse');
    if (navbarCollapse) {
        navbarCollapse.addEventListener('click', function (e) {
            if (e.target.tagName === 'A') {
                const bsCollapse = new bootstrap.Collapse(this);
                bsCollapse.hide();
            }
        }, true);
    }
});