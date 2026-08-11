document.addEventListener('DOMContentLoaded', () => {
    const timerElement = document.getElementById('quiz-timer');
    if (timerElement) {
        let duration = parseInt(timerElement.dataset.time) || 600; // default 10 mins
        const timer = setInterval(() => {
            let minutes = Math.floor(duration / 60);
            let seconds = duration % 60;
            timerElement.textContent = `${minutes}:${seconds < 10 ? '0' : ''}${seconds}`;
            if (--duration < 0) {
                clearInterval(timer);
                alert('Time expired! Submitting quiz automatically.');
                document.getElementById('quiz-form').submit();
            }
        }, 1000);
    }
});