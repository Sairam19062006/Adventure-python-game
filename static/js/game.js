document.addEventListener('DOMContentLoaded', function() {
    // Initialize sound preference
    if (localStorage.getItem('soundEnabled') === null) {
        localStorage.setItem('soundEnabled', 'true');
    }
    window.soundEnabled = localStorage.getItem('soundEnabled') === 'true';
    document.getElementById('soundToggle').textContent = 
        window.soundEnabled ? '🔊 Sound On' : '🔇 Sound Off';

    // Button click effects
    document.querySelectorAll('.choice-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            this.classList.add('btn-clicked');
            setTimeout(() => this.classList.remove('btn-clicked'), 200);
            
            const soundFile = this.dataset.sound;
            if (soundFile && window.soundEnabled) {
                const audio = new Audio(`/static/sounds/${soundFile}`);
                audio.volume = 0.3;
                audio.play().catch(e => console.log("Audio play failed:", e));
            }
        });
    });

    // Sound toggle
    document.getElementById('soundToggle').addEventListener('click', function() {
        window.soundEnabled = !window.soundEnabled;
        localStorage.setItem('soundEnabled', window.soundEnabled);
        this.textContent = window.soundEnabled ? '🔊 Sound On' : '🔇 Sound Off';
        this.classList.add('animate__rubberBand');
        setTimeout(() => this.classList.remove('animate__rubberBand'), 1000);
    });

    // Flash new alerts
    const alert = document.querySelector('.alert');
    if (alert) {
        alert.classList.add('animate__flash');
    }
});