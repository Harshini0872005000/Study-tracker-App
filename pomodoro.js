// Simple Pomodoro Timer
(function() {
    // Check if already initialized
    if (window.pomodoroInitialized) return;
    window.pomodoroInitialized = true;
    
    // Timer state
    let timer;
    let timeLeft = 25 * 60; // 25 minutes in seconds
    let isRunning = false;
    let isBreak = false;
    let lastUpdate = Date.now();
    let pomodorosCompleted = 0;

    // Initialize when DOM is ready
    document.addEventListener('DOMContentLoaded', function() {
        // Get DOM elements
        const timerDisplay = document.getElementById('pomodoro-timer');
        const statusDisplay = document.getElementById('pomodoro-status');
        const startBtn = document.getElementById('start-pomodoro');
        const pauseBtn = document.getElementById('pause-pomodoro');
        const resetBtn = document.getElementById('reset-pomodoro');
        const toggleBtn = document.getElementById('toggle-pomodoro');
        const container = document.getElementById('pomodoro-container');
        
        // Load saved state
        const savedState = localStorage.getItem('pomodoroState');
        if (savedState) {
            try {
                const state = JSON.parse(savedState);
                timeLeft = state.timeLeft;
                isRunning = state.isRunning;
                isBreak = state.isBreak;
                lastUpdate = state.lastUpdate || Date.now();
                pomodorosCompleted = state.pomodorosCompleted || 0;
                
                // Update time if timer was running
                if (isRunning) {
                    const elapsed = Math.floor((Date.now() - lastUpdate) / 1000);
                    timeLeft = Math.max(0, timeLeft - elapsed);
                    if (timeLeft <= 0) timerComplete();
                }
            } catch (e) {
                console.error('Error loading state:', e);
            }
        }

        // Update display
        function updateDisplay() {
            if (!timerDisplay || !statusDisplay) return;
            
            const minutes = Math.floor(timeLeft / 60);
            const seconds = timeLeft % 60;
            timerDisplay.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
            statusDisplay.textContent = isRunning ? (isBreak ? 'On Break' : 'Working') : (isBreak ? 'Break Time!' : 'Ready to work');
        }

        // Update UI
        function updateUI() {
            if (!startBtn || !pauseBtn) return;
            startBtn.classList.toggle('hidden', isRunning);
            pauseBtn.classList.toggle('hidden', !isRunning);
        }

        // Save state
        function saveState() {
            const state = {
                timeLeft,
                isRunning,
                isBreak,
                lastUpdate: Date.now(),
                pomodorosCompleted
            };
            localStorage.setItem('pomodoroState', JSON.stringify(state));
        }

        // Timer complete handler
        function timerComplete() {
            clearInterval(timer);
            isRunning = false;
            
            // Toggle between work and break
            isBreak = !isBreak;
            timeLeft = isBreak ? (pomodorosCompleted % 4 === 3 ? 15 : 5) * 60 : 25 * 60;
            
            // Play sound
            try {
                new Audio('https://assets.mixkit.co/active_storage/sfx/2570/2570-preview.mp3').play();
            } catch (e) {}
            
            // Auto-start next session
            if (isBreak) pomodorosCompleted++;
            setTimeout(() => startTimer(), 2000);
        }

        // Start timer
        function startTimer() {
            if (isRunning) return;
            isRunning = true;
            lastUpdate = Date.now();
            updateUI();
            
            timer = setInterval(() => {
                const now = Date.now();
                const elapsed = Math.floor((now - lastUpdate) / 1000);
                lastUpdate = now;
                
                timeLeft = Math.max(0, timeLeft - elapsed);
                updateDisplay();
                
                if (timeLeft <= 0) {
                    clearInterval(timer);
                    timerComplete();
                }
                
                saveState();
            }, 1000);
            
            saveState();
        }

        // Pause timer
        function pauseTimer() {
            clearInterval(timer);
            isRunning = false;
            updateUI();
            saveState();
        }

        // Reset timer
        function resetTimer() {
            clearInterval(timer);
            isRunning = false;
            isBreak = false;
            timeLeft = 25 * 60;
            lastUpdate = Date.now();
            updateDisplay();
            updateUI();
            saveState();
        }

        // Toggle visibility
        function toggleTimer() {
            if (!container || !toggleBtn) return;
            container.classList.toggle('hidden');
            const icon = toggleBtn.querySelector('i');
            if (!icon) return;
            const isHidden = container.classList.contains('hidden');
            icon.className = isHidden ? 'fas fa-plus' : 'fas fa-window-minimize';
        }

        // Event listeners
        if (startBtn) startBtn.addEventListener('click', startTimer);
        if (pauseBtn) pauseBtn.addEventListener('click', pauseTimer);
        if (resetBtn) resetBtn.addEventListener('click', resetTimer);
        if (toggleBtn) toggleBtn.addEventListener('click', toggleTimer);

        // Initial update
        updateDisplay();
        updateUI();
    });
})();
