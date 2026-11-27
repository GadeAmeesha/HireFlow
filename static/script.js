document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("applicationForm");

    if (form) {
        form.addEventListener("submit", () => {
            const button = form.querySelector('button[type="submit"]');

            button.disabled = true;
            button.textContent = "Submitting Application...";
        });

        window.addEventListener("pageshow", () => {
            const button = form.querySelector('button[type="submit"]');

            button.disabled = false;
            button.textContent = "Submit Application";
        });
    }

    const cards = document.querySelectorAll(".job-card");

    if ("IntersectionObserver" in window &&
        !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {

        const observer = new IntersectionObserver(entries => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.animate(
                        [
                            { opacity: 0, transform: "translateY(25px)" },
                            { opacity: 1, transform: "translateY(0)" }
                        ],
                        { duration: 600, easing: "ease-out" }
                    );

                    observer.unobserve(entry.target);
                }
            });
        });

        cards.forEach(card => observer.observe(card));
    }

});
