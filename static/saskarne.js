"use strict";

// Saites darbojas arī bez JavaScript: tad atveras pilns instrumenta skats.
document.addEventListener("click", (event) => {
    const opener = event.target.closest("[data-atvert-logu]");
    if (opener && !event.ctrlKey && !event.metaKey && !event.shiftKey && event.button === 0) {
        const dialog = document.getElementById(opener.dataset.atvertLogu);
        if (dialog && typeof dialog.showModal === "function") {
            event.preventDefault();
            dialog.showModal();
            document.body.classList.add("logs-atverts");
        }
    }
    const closer = event.target.closest("[data-aizvert-logu]");
    if (closer) closer.closest("dialog").close();
});

document.querySelectorAll("dialog.instrumenta-logs").forEach((dialog) => {
    dialog.addEventListener("close", () => document.body.classList.remove("logs-atverts"));
    dialog.addEventListener("click", (event) => {
        if (event.target !== dialog) return;
        const rect = dialog.getBoundingClientRect();
        if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
    });
});
