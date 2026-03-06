// Configuration de l'API
const API_BASE = '/api/v1';
const API_ENDPOINTS = {
    speakers: `${API_BASE}/speakers`,
    identifications: `${API_BASE}/identifications`,
    health: `${API_BASE}/health`
};

// Global state
let mediaRecorder = null;
let audioChunks = [];
let recordingStartTime = null;
let timerInterval = null;
let enrolledAudioFiles = [];
let isRecording = false;
let currentSpeakerId = null; // Pour les mises à jour
let currentSpeakerExistingSamples = 0; // Nombre de samples déjà enregistrés
let allSpeakers = []; // Cache des speakers pour éviter des requêtes répétées
const MAX_TOTAL_SAMPLES = 10; // Limite maximale de samples

// Cache DOM elements
const elements = {};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    cacheElements();
    loadSpeakers();
    setupEventListeners();
    checkMicrophonePermission();
});

function cacheElements() {
    // Enroll elements
    elements.enrollRecordBtn = document.getElementById('enroll-record-btn');
    elements.enrollStatus = document.getElementById('enroll-status');
    elements.enrollTimer = document.getElementById('enroll-timer');
    elements.enrollCountBadge = document.getElementById('enroll-count-badge');
    elements.enrollSamples = document.getElementById('enroll-samples');
    elements.enrollSubmitBtn = document.getElementById('enroll-submit-btn');
    elements.speakerName = document.getElementById('speaker-name');
    elements.existingSpeakers = document.getElementById('existing-speakers');
    
    // Identify elements
    elements.identifyRecordBtn = document.getElementById('identify-record-btn');
    elements.identifyStatus = document.getElementById('identify-status');
    elements.identifyTimer = document.getElementById('identify-timer');
    elements.identifyResult = document.getElementById('identify-result');
    elements.confidenceThreshold = document.getElementById('confidence-threshold');
    elements.thresholdValue = document.getElementById('threshold-value');
    
    // Manage elements
    elements.speakersList = document.getElementById('speakers-list');
    elements.refreshSpeakersBtn = document.getElementById('refresh-speakers-btn');
}

function setupEventListeners() {
    // Enroll tab
    elements.enrollRecordBtn.addEventListener('click', () => toggleRecording('enroll'));
    elements.enrollSubmitBtn.addEventListener('click', submitEnrollment);
    elements.existingSpeakers.addEventListener('sl-change', handleExistingSpeakerSelection);

    // Identify tab
    elements.identifyRecordBtn.addEventListener('click', () => toggleRecording('identify'));
    elements.confidenceThreshold.addEventListener('sl-change', (e) => {
        elements.thresholdValue.textContent = e.target.value;
    });

    // Manage tab
    elements.refreshSpeakersBtn.addEventListener('click', loadSpeakers);
}

async function checkMicrophonePermission() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        stream.getTracks().forEach(track => track.stop());
    } catch (error) {
        showAlert('Microphone access denied. Please enable microphone permissions.', 'warning');
    }
}

async function toggleRecording(mode) {
    if (isRecording) {
        stopRecording(mode);
    } else {
        await startRecording(mode);
    }
}

async function startRecording(mode) {
    try {
        console.log(`[DEBUG] 📱 Starting recording in ${mode} mode`);
        
        // Contraintes audio optimisées pour la reconnaissance vocale
        const stream = await navigator.mediaDevices.getUserMedia({ 
            audio: {
                // Traitement du signal
                echoCancellation: true,      // ✅ Annulation d'écho
                noiseSuppression: true,      // ✅ Suppression de bruit
                autoGainControl: true,       // ✅ Contrôle automatique du gain
                
                // Paramètres d'enregistrement
                sampleRate: 16000,           // 16kHz pour la reconnaissance vocale
                channelCount: 1,             // Mono (suffisant pour la voix)
            } 
        });

        console.log(`[DEBUG] 🎤 Microphone stream obtained`);

        // Try to use audio/webm;codecs=opus for better compatibility
        let mimeType = 'audio/webm;codecs=opus';
        if (!MediaRecorder.isTypeSupported(mimeType)) {
            mimeType = 'audio/webm';
            console.log('[DEBUG] ⚠️ opus codec not supported, using default webm');
        }

        mediaRecorder = new MediaRecorder(stream, { 
            mimeType: mimeType,
            audioBitsPerSecond: 128000  // 128 kbps for good quality
        });
        audioChunks = [];
        isRecording = true;

        const recordBtn = elements[`${mode}RecordBtn`];
        const statusEl = elements[`${mode}Status`];
        
        recordBtn.classList.add('recording');
        recordBtn.textContent = '⏹️';
        statusEl.textContent = 'Recording... Click to stop';

        recordingStartTime = Date.now();
        startTimer(mode);

        mediaRecorder.ondataavailable = event => {
            if (event.data && event.data.size > 0) {
                console.log(`[DEBUG] 📦 Audio chunk received: ${event.data.size} bytes, type: ${event.data.type}`);
                audioChunks.push(event.data);
            }
        };

        mediaRecorder.onstop = () => {
            console.log(`[DEBUG] ⏸️ MediaRecorder stopped, processing ${audioChunks.length} chunks`);
            
            // Ensure we have audio data
            if (audioChunks.length === 0) {
                console.error('[DEBUG] ❌ No audio chunks recorded!');
                showAlert('Recording failed: No audio data captured', 'danger');
                stream.getTracks().forEach(track => track.stop());
                return;
            }
            
            // Create blob from all chunks
            const audioBlob = new Blob(audioChunks, { type: mimeType });
            console.log(`[DEBUG] 🎵 Recording stopped. Blob created:`);
            console.log(`[DEBUG]    - Size: ${audioBlob.size} bytes (${(audioBlob.size / 1024).toFixed(2)} KB)`);
            console.log(`[DEBUG]    - Type: ${audioBlob.type}`);
            console.log(`[DEBUG]    - Chunks: ${audioChunks.length}`);
            
            // Validate blob size
            if (audioBlob.size < 100) {
                console.error('[DEBUG] ❌ Audio blob too small, recording may be corrupted');
                showAlert('Recording failed: Audio file too small', 'danger');
                stream.getTracks().forEach(track => track.stop());
                return;
            }
            
            handleRecordingComplete(mode, audioBlob);
            stream.getTracks().forEach(track => track.stop());
        };

        // Request data every 100ms to ensure we get chunks
        mediaRecorder.start(100);
        console.log(`[DEBUG] ▶️ MediaRecorder started with 100ms timeslice`);
    } catch (error) {
        console.error(`[DEBUG] ❌ Failed to access microphone:`, error);
        showAlert('Failed to access microphone: ' + error.message, 'danger');
        isRecording = false;
    }
}

function stopRecording(mode) {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        isRecording = false;
        stopTimer();

        const recordBtn = elements[`${mode}RecordBtn`];
        const statusEl = elements[`${mode}Status`];
        
        recordBtn.classList.remove('recording');
        recordBtn.textContent = '🎙️';
        statusEl.textContent = mode === 'enroll' ? 'Click to record training sample' : 'Click to speak';
    }
}

function startTimer(mode) {
    const timerEl = elements[`${mode}Timer`];
    timerInterval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - recordingStartTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        timerEl.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
    }, 100);
}

function stopTimer() {
    if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
    }
}

function handleRecordingComplete(mode, audioBlob) {
    if (mode === 'enroll') {
        addEnrollmentSample(audioBlob);
    } else {
        identifySpeaker(audioBlob);
    }
}

function addEnrollmentSample(audioBlob) {
    const totalSamples = currentSpeakerExistingSamples + enrolledAudioFiles.length;
    
    // Vérifier la limite de 10 samples
    if (totalSamples >= MAX_TOTAL_SAMPLES) {
        showAlert(`Maximum of ${MAX_TOTAL_SAMPLES} samples reached!`, 'warning');
        return;
    }
    
    // Use .webm extension since that's the actual format
    const file = new File([audioBlob], `sample_${Date.now()}.webm`, { type: 'audio/webm' });
    enrolledAudioFiles.push(file);
    updateEnrollmentUI();
}

function updateEnrollmentUI() {
    const newSamplesCount = enrolledAudioFiles.length;
    const existingSamplesCount = currentSpeakerExistingSamples;
    const totalCount = existingSamplesCount + newSamplesCount;
    
    if (currentSpeakerId) {
        // Mode mise à jour d'un speaker existant
        displayExistingSamples({ 
            id: currentSpeakerId, 
            n_utterances: existingSamplesCount 
        });
    } else {
        // Mode création d'un nouveau speaker
        elements.enrollSamples.innerHTML = enrolledAudioFiles.map((file, index) => `
            <div class="audio-sample new-sample">
                <div class="audio-sample-icon">🎵</div>
                <div class="audio-sample-name">Sample ${index + 1}</div>
                <button class="audio-sample-remove" onclick="removeEnrollmentSample(${index})">×</button>
            </div>
        `).join('');

        // Update badge
        elements.enrollCountBadge.textContent = `${newSamplesCount} / ${MAX_TOTAL_SAMPLES} samples`;
        elements.enrollCountBadge.variant = newSamplesCount >= 3 ? 'success' : 'neutral';
        
        // Enable/disable submit button (minimum 3 pour un nouveau speaker)
        elements.enrollSubmitBtn.disabled = newSamplesCount < 3;
        
        // Disable recording if limit reached
        if (newSamplesCount >= MAX_TOTAL_SAMPLES) {
            elements.enrollRecordBtn.disabled = true;
            elements.enrollStatus.textContent = 'Maximum samples reached (10/10)';
        } else {
            elements.enrollRecordBtn.disabled = false;
            elements.enrollStatus.textContent = 'Click to record training sample';
        }
    }

    // Reset timer
    elements.enrollTimer.textContent = '0:00';
}

function removeEnrollmentSample(index) {
    enrolledAudioFiles.splice(index, 1);
    updateEnrollmentUI();
}

async function handleExistingSpeakerSelection(e) {
    const speakerId = e.target.value;
    
    if (!speakerId) {
        // Reset si l'utilisateur désélectionne
        currentSpeakerId = null;
        currentSpeakerExistingSamples = 0;
        elements.speakerName.value = '';
        enrolledAudioFiles = [];
        updateEnrollmentUI();
        return;
    }
    
    // Trouver le speaker sélectionné
    const speaker = allSpeakers.find(s => s.id === speakerId);
    
    if (speaker) {
        // Remplir le nom automatiquement
        elements.speakerName.value = speaker.name;
        
        // Définir le speaker actuel
        currentSpeakerId = speaker.id;
        currentSpeakerExistingSamples = speaker.n_utterances;
        
        // Afficher les samples existants comme des "phantom samples"
        enrolledAudioFiles = [];
        displayExistingSamples(speaker);
        
        showAlert(`Loaded "${speaker.name}" with ${speaker.n_utterances} existing samples. You can add up to ${MAX_TOTAL_SAMPLES - speaker.n_utterances} more.`, 'primary');
    }
}

function displayExistingSamples(speaker) {
    const existingSamplesCount = speaker.n_utterances;
    const newSamplesCount = enrolledAudioFiles.length;
    const totalCount = existingSamplesCount + newSamplesCount;
    
    // Afficher les samples existants + nouveaux
    let samplesHTML = '';
    
    // Afficher les samples existants (non supprimables)
    for (let i = 0; i < existingSamplesCount; i++) {
        samplesHTML += `
            <div class="audio-sample existing-sample">
                <div class="audio-sample-icon">🎵</div>
                <div class="audio-sample-name">Existing ${i + 1}</div>
                <div class="audio-sample-badge">✓</div>
            </div>
        `;
    }
    
    // Afficher les nouveaux samples (supprimables)
    enrolledAudioFiles.forEach((file, index) => {
        samplesHTML += `
            <div class="audio-sample new-sample">
                <div class="audio-sample-icon">🎵</div>
                <div class="audio-sample-name">New ${index + 1}</div>
                <button class="audio-sample-remove" onclick="removeEnrollmentSample(${index})">×</button>
            </div>
        `;
    });
    
    elements.enrollSamples.innerHTML = samplesHTML;
    
    // Update badge
    elements.enrollCountBadge.textContent = `${totalCount} / ${MAX_TOTAL_SAMPLES} samples`;
    elements.enrollCountBadge.variant = totalCount >= 3 ? 'success' : 'neutral';
    
    // Enable/disable submit button
    // Pour la mise à jour, on peut soumettre dès qu'il y a au moins 1 nouveau sample
    elements.enrollSubmitBtn.disabled = newSamplesCount < 1;
    
    // Disable recording button if we've reached the limit
    if (totalCount >= MAX_TOTAL_SAMPLES) {
        elements.enrollRecordBtn.disabled = true;
        elements.enrollStatus.textContent = 'Maximum samples reached (10/10)';
        showAlert(`Maximum of ${MAX_TOTAL_SAMPLES} samples reached for this speaker.`, 'warning');
    } else {
        elements.enrollRecordBtn.disabled = false;
        elements.enrollStatus.textContent = `Click to record training sample (${totalCount}/${MAX_TOTAL_SAMPLES})`;
    }
    
    // Reset timer
    elements.enrollTimer.textContent = '0:00';
}

async function submitEnrollment() {
    const speakerName = elements.speakerName.value.trim();
    
    if (!speakerName) {
        showAlert('Please enter a speaker name', 'warning');
        return;
    }

    // Validation différente selon le mode
    if (currentSpeakerId) {
        // Mode mise à jour : au moins 1 nouveau sample
        if (enrolledAudioFiles.length < 1) {
            showAlert('Please record at least 1 new sample to update the profile', 'warning');
            return;
        }
    } else {
        // Mode création : minimum 3 samples
        if (enrolledAudioFiles.length < 3) {
            showAlert('Please record at least 3 training samples', 'warning');
            return;
        }
    }

    console.log(`[DEBUG] 📤 Submitting enrollment for speaker: ${speakerName}`);
    console.log(`[DEBUG] 📁 Files to send: ${enrolledAudioFiles.length}`);
    
    elements.enrollSubmitBtn.loading = true;

    const formData = new FormData();
    formData.append('name', speakerName);
    enrolledAudioFiles.forEach((file, index) => {
        console.log(`[DEBUG] 📎 Adding file ${index + 1}/${enrolledAudioFiles.length}:`);
        console.log(`[DEBUG]    - Name: ${file.name}`);
        console.log(`[DEBUG]    - Size: ${file.size} bytes (${(file.size / 1024).toFixed(2)} KB)`);
        console.log(`[DEBUG]    - Type: ${file.type}`);
        formData.append('audio_files', file, `sample_${index}.webm`);
    });

    try {
        // Check if we're updating an existing speaker
        const url = currentSpeakerId 
            ? `${API_ENDPOINTS.speakers}/${currentSpeakerId}`
            : API_ENDPOINTS.speakers;
        
        const method = currentSpeakerId ? 'PUT' : 'POST';
        const actionText = currentSpeakerId ? 'updated' : 'created';

        console.log(`[DEBUG] 🌐 Sending ${method} request to: ${url}`);

        const response = await fetch(url, {
            method: method,
            body: formData
        });

        console.log(`[DEBUG] 📨 Response received: ${response.status} ${response.statusText}`);

        const result = await response.json();

        if (result.success) {
            console.log(`[DEBUG] ✅ Enrollment successful:`, result);
            showAlert(result.message || `Speaker profile ${actionText} successfully!`, 'success');
            
            // Reset form complètement
            elements.speakerName.value = '';
            elements.existingSpeakers.value = ''; // Reset dropdown
            enrolledAudioFiles = [];
            currentSpeakerId = null;
            currentSpeakerExistingSamples = 0;
            updateEnrollmentUI();
            loadSpeakers();
        } else {
            console.error('[DEBUG] ❌ Enrollment error:', result.error);
            showAlert(result.error || 'Enrollment failed', 'danger');
        }
    } catch (error) {
        console.error('[DEBUG] ❌ Network error during enrollment:', error);
        showAlert('Network error: ' + error.message, 'danger');
    } finally {
        elements.enrollSubmitBtn.loading = false;
    }
}

async function identifySpeaker(audioBlob) {
    console.log(`[DEBUG] 🔍 Starting speaker identification`);
    console.log(`[DEBUG] 📦 Audio blob to identify:`);
    console.log(`[DEBUG]    - Size: ${audioBlob.size} bytes (${(audioBlob.size / 1024).toFixed(2)} KB)`);
    console.log(`[DEBUG]    - Type: ${audioBlob.type}`);
    
    elements.identifyResult.innerHTML = '<sl-spinner style="font-size: 3rem;"></sl-spinner>';

    const threshold = parseFloat(elements.confidenceThreshold.value);
    console.log(`[DEBUG] 🎯 Confidence threshold: ${threshold}`);
    
    const formData = new FormData();
    formData.append('audio_file', audioBlob, 'query.webm');
    formData.append('threshold', threshold);
    
    console.log(`[DEBUG] 📎 File attached to FormData: query.webm`);

    try {
        console.log(`[DEBUG] 🌐 Sending POST request to: ${API_ENDPOINTS.identifications}`);
        
        const response = await fetch(API_ENDPOINTS.identifications, {
            method: 'POST',
            body: formData
        });

        console.log(`[DEBUG] 📨 Response received: ${response.status} ${response.statusText}`);

        const result = await response.json();

        if (result.success) {
            console.log(`[DEBUG] ✅ Identification successful:`, result.identification);
            displayIdentificationResult(result.identification);
        } else {
            console.error('[DEBUG] ❌ Identification error:', result.error);
            showAlert(result.error || 'Identification failed', 'danger');
            elements.identifyResult.innerHTML = '';
        }
    } catch (error) {
        console.error('[DEBUG] ❌ Network error during identification:', error);
        showAlert('Network error: ' + error.message, 'danger');
        elements.identifyResult.innerHTML = '';
    }

    // Reset timer
    elements.identifyTimer.textContent = '0:00';
}

function displayIdentificationResult(identification) {
    const isKnown = identification.is_known;
    const confidencePercent = (identification.confidence * 100).toFixed(1);

    elements.identifyResult.innerHTML = `
        <div class="result-card ${isKnown ? '' : 'unknown'}">
            <div class="result-speaker">${isKnown ? '✅' : '❓'} ${identification.speaker_name}</div>
            <div class="result-confidence">Confidence: ${confidencePercent}%</div>
            <div class="confidence-bar">
                <div class="confidence-fill" style="width: ${confidencePercent}%"></div>
            </div>
        </div>
    `;
}

async function loadSpeakers() {
    try {
        const response = await fetch(API_ENDPOINTS.speakers);
        const result = await response.json();

        if (result.success) {
            allSpeakers = result.speakers; // Mettre en cache
            displaySpeakers(result.speakers);
            updateExistingSpeakersDropdown(result.speakers);
        }
    } catch (error) {
        console.error('Failed to load speakers:', error);
    }
}

function updateExistingSpeakersDropdown(speakers) {
    // Remove existing options except the placeholder
    const currentOptions = elements.existingSpeakers.querySelectorAll('sl-option:not([value=""])');
    currentOptions.forEach(opt => opt.remove());

    // Add new options
    const fragment = document.createDocumentFragment();
    speakers.forEach(speaker => {
        const option = document.createElement('sl-option');
        option.value = speaker.id;  // Use ID instead of name
        option.textContent = `${speaker.name} (${speaker.n_utterances} samples)`;
        fragment.appendChild(option);
    });
    elements.existingSpeakers.appendChild(fragment);
}

function displaySpeakers(speakers) {
    if (speakers.length === 0) {
        elements.speakersList.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">🎭</div>
                <div class="empty-state-text">No speakers enrolled yet</div>
            </div>
        `;
        return;
    }

    elements.speakersList.innerHTML = speakers.map(speaker => `
        <div class="speaker-card">
            <div class="speaker-card-header">
                <div class="speaker-name">👤 ${speaker.name}</div>
                <sl-button variant="danger" size="small" onclick="deleteSpeaker('${speaker.id}')">
                    <sl-icon name="trash"></sl-icon>
                </sl-button>
            </div>
            <div class="speaker-utterances">
                <sl-icon name="mic"></sl-icon>
                <span>${speaker.n_utterances} training samples</span>
            </div>
            <div style="margin-top: 0.5rem; font-size: 0.85rem; color: #718096;">
                Created: ${new Date(speaker.created_at).toLocaleDateString()}
            </div>
        </div>
    `).join('');
}

async function deleteSpeaker(speakerId) {
    // Find speaker name for confirmation
    const speakers = await (await fetch(API_ENDPOINTS.speakers)).json();
    const speaker = speakers.speakers.find(s => s.id === speakerId);
    const speakerName = speaker ? speaker.name : 'this speaker';
    
    if (!confirm(`Are you sure you want to delete "${speakerName}"?`)) {
        return;
    }

    try {
        const response = await fetch(`${API_ENDPOINTS.speakers}/${speakerId}`, {
            method: 'DELETE'
        });

        const result = await response.json();

        if (result.success) {
            showAlert(result.message, 'success');
            loadSpeakers();
        } else {
            console.error('Deletion error:', result.error);
            showAlert(result.error || 'Deletion failed', 'danger');
        }
    } catch (error) {
        console.error('Network error during deletion:', error);
        showAlert('Network error: ' + error.message, 'danger');
    }
}

function showAlert(message, variant = 'primary') {
    // Log to console for debugging
    console.log(`[${variant.toUpperCase()}] ${message}`);
    
    const alert = document.createElement('sl-alert');
    alert.variant = variant;
    alert.closable = true;
    alert.duration = 3000;
    
    const icon = document.createElement('sl-icon');
    icon.name = variant === 'success' ? 'check-circle' : 
                variant === 'danger' ? 'exclamation-octagon' : 
                variant === 'warning' ? 'exclamation-triangle' : 
                'info-circle';
    icon.slot = 'icon';
    
    alert.appendChild(icon);
    
    // Create text node to avoid XSS
    const textNode = document.createTextNode(message);
    alert.appendChild(textNode);
    
    document.body.appendChild(alert);
    
    // Use setTimeout to ensure the element is fully registered
    setTimeout(() => {
        try {
            if (typeof alert.toast === 'function') {
                alert.toast();
            } else {
                // Fallback: manually show the alert
                alert.open = true;
                console.warn('toast() method not available, using fallback');
            }
        } catch (e) {
            console.error('Error showing alert:', e);
            // Last resort: show as regular alert
            alert.open = true;
        }
    }, 50);
}
