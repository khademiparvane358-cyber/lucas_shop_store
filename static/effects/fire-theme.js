
(function () {
    "use strict";

    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        return;
    }

    const layer = document.createElement("div");
    layer.className = "fire-particles";
    layer.setAttribute("aria-hidden", "true");

    const count = window.innerWidth < 650 ? 12 : 24;

    for (let i = 0; i < count; i++) {
        const particle = document.createElement("span");

        particle.className = "fire-particle";
        particle.style.left = Math.random() * 100 + "%";
        particle.style.animationDuration =
            (5 + Math.random() * 7) + "s";
        particle.style.animationDelay =
            (-Math.random() * 12) + "s";

        layer.appendChild(particle);
    }

    const bottom = document.createElement("div");
    bottom.className = "lucas-fire-bottom";
    bottom.setAttribute("aria-hidden", "true");

    document.body.appendChild(layer);
    document.body.appendChild(bottom);

})();

