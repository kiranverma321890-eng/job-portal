// STATISTICS COUNTER (runs when scrolled into view)
document.addEventListener("DOMContentLoaded", function () {

    const counters = document.querySelectorAll(".counter");
    if (!counters.length) return;

    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    function format(el, value) {
        const target = Number(el.dataset.target) || 0;
        const suffix = el.dataset.suffix !== undefined
            ? el.dataset.suffix
            : (target === 98 ? "%" : "+");
        el.textContent = value.toLocaleString("en-IN") + suffix;
    }

    function animateCounter(el) {
        const target = Number(el.dataset.target) || 0;

        if (reduceMotion) {
            format(el, target);
            return;
        }

        const duration = 1800;
        const start = performance.now();

        function frame(now) {
            const progress = Math.min((now - start) / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
            format(el, Math.round(target * eased));
            if (progress < 1) requestAnimationFrame(frame);
        }

        requestAnimationFrame(frame);
    }

    if (!("IntersectionObserver" in window)) {
        counters.forEach(animateCounter);
        return;
    }

    const observer = new IntersectionObserver((entries, obs) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                animateCounter(entry.target);
                obs.unobserve(entry.target);
            }
        });
    }, { threshold: 0.4 });

    counters.forEach(c => observer.observe(c));
});
// STATISTICS COUNTER END

// SCROLL REVEAL
document.addEventListener("DOMContentLoaded", function () {

    if (!("IntersectionObserver" in window)) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    const targets = document.querySelectorAll(
        ".glass-card, .job-card, .dash-card, .dash-stat, .review-card"
    );

    // Review cards are inside an infinite marquee; animating them would fight the scroll.
    const items = Array.from(targets).filter(el => !el.closest(".review-track"));

    const observer = new IntersectionObserver((entries, obs) => {
        entries.forEach(entry => {
            if (!entry.isIntersecting) return;

            const el = entry.target;
            el.classList.add("is-visible");
            obs.unobserve(el);

            // Remove helper classes afterwards so hover transforms work again
            setTimeout(() => el.classList.remove("reveal", "is-visible"), 800);
        });
    }, { threshold: 0.12 });

    items.forEach(el => {
        el.classList.add("reveal");
        observer.observe(el);
    });
});
// SCROLL REVEAL END

// FAQ SEARCH
document.addEventListener("DOMContentLoaded", () => {
    const search = document.getElementById("faqSearch");
    if (!search) return;

    const items = document.querySelectorAll(".faq-item");

    search.addEventListener("input", function () {
        const value = this.value.trim().toLowerCase();

        items.forEach(item => {
            const match = item.innerText.toLowerCase().includes(value);
            item.style.display = match ? "" : "none";
        });
    });
});
// FAQ SEARCH END

// CONTACT FORM VALIDATION
(function () {
    const form = document.getElementById("contactForm");
    if (!form) return;

    form.addEventListener("submit", function (e) {
        if (!form.checkValidity()) {
            e.preventDefault();
            e.stopPropagation();
        } else {
            // Prevent double submits; the POST still goes to the Django view
            const btn = form.querySelector("[type='submit']");
            if (btn) btn.disabled = true;
        }
        form.classList.add("was-validated");
    }, false);
})();
// CONTACT FORM VALIDATION END
