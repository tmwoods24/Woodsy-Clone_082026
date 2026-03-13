// --- Demo Exhausted Banner ---

function showDemoExhaustedBanner(anchorEl) {
    // Remove any existing banner
    const existing = document.getElementById('demo-exhausted-banner');
    if (existing) existing.remove();

    const banner = document.createElement('div');
    banner.id = 'demo-exhausted-banner';
    banner.style.cssText = [
        'background:#fff3cd', 'border:1px solid #ffc107', 'border-radius:8px',
        'padding:1rem 1.25rem', 'margin-top:1rem', 'color:#333', 'font-size:.95rem',
    ].join(';');
    banner.innerHTML = `
        <strong>You've used your free demo access.</strong>
        <span style="margin-left:.25rem">
            <a href="/pricing" style="color:#2563eb;text-decoration:underline">Choose a plan to continue</a>.
        </span>
    `;

    const target = anchorEl || document.body;
    target.insertAdjacentElement('afterend', banner);
    banner.scrollIntoView({ behavior: 'smooth', block: 'center' });
}


// --- Upload Page ---

const CATEGORIES = [
    'diligence_research',
    'third_party',
    'customer_references',
    'company_materials',
    'web_research',
];

const MAX_UPLOAD_SIZE_MB = 100;

// Track files per category
let categoryFiles = {};

function initUploadPage() {
    const form = document.getElementById('upload-form');
    const submitBtn = document.getElementById('submit-btn');
    if (!form) return;

    CATEGORIES.forEach(cat => {
        categoryFiles[cat] = [];
        const section = document.querySelector(`.category-section[data-category="${cat}"]`);
        const zone = section.querySelector('.upload-zone');
        const input = zone.querySelector('input[type="file"]');

        // Click to browse
        zone.addEventListener('click', (e) => {
            if (e.target.tagName === 'INPUT') return;
            input.click();
        });

        // Drag and drop
        zone.addEventListener('dragover', (e) => {
            e.preventDefault();
            zone.classList.add('drag-over');
        });
        zone.addEventListener('dragleave', () => {
            zone.classList.remove('drag-over');
        });
        zone.addEventListener('drop', (e) => {
            e.preventDefault();
            zone.classList.remove('drag-over');
            addFiles(cat, e.dataTransfer.files);
            renderFileList(cat);
        });

        input.addEventListener('change', () => {
            addFiles(cat, input.files);
            input.value = '';
            renderFileList(cat);
        });
    });

    // Custom submit — build FormData with category-tagged files
    form.addEventListener('submit', (e) => {
        e.preventDefault();

        // Check total file size before uploading
        const totalBytes = CATEGORIES.reduce((sum, cat) =>
            sum + categoryFiles[cat].reduce((s, f) => s + f.size, 0), 0);
        const totalMB = totalBytes / (1024 * 1024);
        if (totalMB > MAX_UPLOAD_SIZE_MB) {
            alert(`Total upload size (${totalMB.toFixed(1)} MB) exceeds the ${MAX_UPLOAD_SIZE_MB} MB limit. Please remove some files.`);
            return;
        }

        submitBtn.disabled = true;
        submitBtn.textContent = 'Uploading...';

        const formData = new FormData();
        formData.append('company_name', document.getElementById('company_name').value);
        formData.append('model', document.getElementById('model').value);

        // Append each file with its category
        CATEGORIES.forEach(cat => {
            categoryFiles[cat].forEach(file => {
                formData.append('files', file);
                formData.append('categories', cat);
            });
        });

        // Append LinkedIn URLs
        const companyLi = document.getElementById('company_linkedin_url');
        if (companyLi && companyLi.value.trim()) {
            formData.append('company_linkedin_url', companyLi.value.trim());
        }

        const founderRows = document.querySelectorAll('.founder-linkedin-row');
        founderRows.forEach(row => {
            const name = row.querySelector('.founder-name-input').value.trim();
            const url = row.querySelector('.founder-url-input').value.trim();
            if (name && url) {
                formData.append('founder_names_li', name);
                formData.append('founder_linkedin_urls', url);
            }
        });

        fetch('/api/jobs', { method: 'POST', body: formData })
            .then(r => {
                if (r.redirected) {
                    window.location.href = r.url;
                } else if (!r.ok) {
                    return r.json().then(d => { throw new Error(d.detail || 'Upload failed'); });
                }
            })
            .catch(err => {
                submitBtn.disabled = false;
                submitBtn.textContent = 'Generate Memo';
                if (err.message === 'demo_exhausted') {
                    showDemoExhaustedBanner(form);
                } else {
                    alert(err.message);
                }
            });
    });
}

function addFiles(category, fileListObj) {
    for (const file of fileListObj) {
        const exists = categoryFiles[category].some(f => f.name === file.name && f.size === file.size);
        if (!exists) {
            categoryFiles[category].push(file);
        }
    }
    updateSubmitButton();
}

function removeFile(category, index) {
    categoryFiles[category].splice(index, 1);
    renderFileList(category);
    updateSubmitButton();
}

function renderFileList(category) {
    const section = document.querySelector(`.category-section[data-category="${category}"]`);
    const fileList = section.querySelector('.file-list');
    fileList.innerHTML = '';

    categoryFiles[category].forEach((file, i) => {
        const item = document.createElement('div');
        item.className = 'file-item';
        const size = file.size < 1024 * 1024
            ? (file.size / 1024).toFixed(1) + ' KB'
            : (file.size / (1024 * 1024)).toFixed(1) + ' MB';
        item.innerHTML = `
            <span class="file-name">${file.name}</span>
            <span class="file-meta">
                <span class="file-size">${size}</span>
                <button type="button" class="file-remove" onclick="removeFile('${category}', ${i})">&times;</button>
            </span>
        `;
        fileList.appendChild(item);
    });
}

function updateSubmitButton() {
    const total = CATEGORIES.reduce((sum, cat) => sum + categoryFiles[cat].length, 0);
    const btn = document.getElementById('submit-btn');
    if (btn) {
        btn.disabled = total === 0;
        btn.textContent = total > 0 ? `Generate Memo (${total} file${total > 1 ? 's' : ''})` : 'Generate Memo';
    }
}


// --- LinkedIn Founder Rows ---

function addFounderRow() {
    const container = document.getElementById('founder-linkedin-fields');
    const rows = container.querySelectorAll('.founder-linkedin-row');
    const idx = rows.length;
    const row = document.createElement('div');
    row.className = 'founder-linkedin-row';
    row.dataset.index = idx;
    row.innerHTML = `
        <input type="text" name="founder_names_li[]" placeholder="Founder name" class="founder-name-input">
        <input type="url" name="founder_linkedin_urls[]" placeholder="https://www.linkedin.com/in/username/" class="founder-url-input">
        <button type="button" class="btn-remove-founder" onclick="removeFounderRow(this)" title="Remove">&times;</button>
    `;
    container.appendChild(row);
}

function removeFounderRow(btn) {
    const container = document.getElementById('founder-linkedin-fields');
    const rows = container.querySelectorAll('.founder-linkedin-row');
    if (rows.length <= 1) {
        // Don't remove the last row — just clear it
        rows[0].querySelector('.founder-name-input').value = '';
        rows[0].querySelector('.founder-url-input').value = '';
        return;
    }
    btn.closest('.founder-linkedin-row').remove();
}


// --- Job Status Polling ---

let pollStartTime = Date.now();

function pollJobStatus(jobId) {
    pollStartTime = Date.now();
    updateElapsedTime();
    doPoll(jobId);
}

function doPoll(jobId) {
    fetch(`/api/jobs/${jobId}`)
        .then(r => r.json())
        .then(job => {
            const bar = document.getElementById('progress-bar');
            const step = document.getElementById('progress-step');
            const pct = document.getElementById('progress-pct');

            if (bar) bar.style.width = job.progress_pct + '%';
            if (step) step.textContent = job.current_step || 'Waiting...';
            if (pct) pct.textContent = job.progress_pct + '%';

            const badge = document.querySelector('.badge');
            if (badge) {
                badge.className = `badge badge-${job.status}`;
                badge.textContent = job.status.charAt(0).toUpperCase() + job.status.slice(1);
            }

            if (job.status === 'completed') {
                document.getElementById('progress-section').style.display = 'none';
                document.getElementById('download-section').style.display = 'block';

                const el = document.getElementById('result-summary');
                if (el) {
                    el.innerHTML = `
                        <div class="summary-item">
                            Memo generated successfully. Download below to review.
                        </div>
                    `;
                }
                return;
            }

            if (job.status === 'failed') {
                document.getElementById('progress-section').style.display = 'none';
                document.getElementById('error-section').style.display = 'block';
                document.getElementById('error-message').textContent = job.error || 'Unknown error';
                return;
            }

            setTimeout(() => doPoll(jobId), 3000);
        })
        .catch(() => {
            setTimeout(() => doPoll(jobId), 5000);
        });
}

function updateElapsedTime() {
    const el = document.getElementById('elapsed-time');
    if (!el) return;

    setInterval(() => {
        const secs = Math.floor((Date.now() - pollStartTime) / 1000);
        const mins = Math.floor(secs / 60);
        const remSecs = secs % 60;
        el.textContent = `Elapsed: ${mins}m ${remSecs}s`;
    }, 1000);
}


// --- Email Modal ---

function openEmailModal() {
    document.getElementById('email-modal').style.display = 'flex';
    document.getElementById('email-recipients').focus();
}

function closeEmailModal(event) {
    // If called from overlay click, only close if the overlay itself was clicked
    if (event && event.target !== event.currentTarget) return;
    document.getElementById('email-modal').style.display = 'none';
    document.getElementById('email-feedback').textContent = '';
    document.getElementById('email-feedback').className = 'email-feedback';
}

function sendEmail(jobId) {
    const input = document.getElementById('email-recipients');
    const feedback = document.getElementById('email-feedback');
    const sendBtn = document.getElementById('email-send-btn');
    const recipients = input.value.trim();

    if (!recipients) {
        feedback.textContent = 'Please enter at least one email address.';
        feedback.className = 'email-feedback error';
        return;
    }

    sendBtn.disabled = true;
    sendBtn.textContent = 'Sending...';
    feedback.textContent = 'Generating summary and sending email...';
    feedback.className = 'email-feedback sending';

    fetch(`/api/jobs/${jobId}/email`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ recipients: recipients }),
    })
        .then(r => {
            if (!r.ok) return r.json().then(d => { throw new Error(d.detail || 'Send failed'); });
            return r.json();
        })
        .then(data => {
            feedback.textContent = `Sent to ${data.recipients.join(', ')}`;
            feedback.className = 'email-feedback success';
            sendBtn.textContent = 'Sent!';
            setTimeout(() => {
                sendBtn.disabled = false;
                sendBtn.textContent = 'Send';
            }, 3000);
        })
        .catch(err => {
            feedback.textContent = err.message;
            feedback.className = 'email-feedback error';
            sendBtn.disabled = false;
            sendBtn.textContent = 'Send';
        });
}
