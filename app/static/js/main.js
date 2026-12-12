/**
 * Smart Canteen – Frontend Interactions (Phases 2 & 3)
 * Handles responsive mobile navigation toggle and preview/flash notice dismissal.
 */

document.addEventListener("DOMContentLoaded", () => {
    const navToggle = document.getElementById("navToggle");
    const primaryNav = document.getElementById("primaryNav");
    const previewNotice = document.getElementById("previewNotice");
    const previewNoticeText = document.getElementById("previewNoticeText");
    const previewNoticeClose = document.getElementById("previewNoticeClose");

    // 1. Mobile navigation toggle
    if (navToggle && primaryNav) {
        navToggle.addEventListener("click", () => {
            const isOpen = primaryNav.classList.toggle("is-open");
            navToggle.setAttribute("aria-expanded", String(isOpen));
        });

        // Close mobile menu after clicking a navigation link
        primaryNav.querySelectorAll("a").forEach((link) => {
            link.addEventListener("click", () => {
                primaryNav.classList.remove("is-open");
                navToggle.setAttribute("aria-expanded", "false");
            });
        });
    }

    // 2. Display-only notices for preview buttons (Login, Register, available Add to Cart)
    document.querySelectorAll(".js-preview-notice").forEach((element) => {
        element.addEventListener("click", (event) => {
            if (element.disabled || element.getAttribute("aria-disabled") === "true") {
                event.preventDefault();
                return;
            }
            const message = element.getAttribute("data-notice");
            if (!message || !previewNotice || !previewNoticeText) {
                return;
            }
            if (element.tagName === "BUTTON") {
                event.preventDefault();
            }
            previewNoticeText.textContent = message;
            previewNotice.classList.remove("is-hidden");
            previewNotice.scrollIntoView({ behavior: "smooth", block: "nearest" });
        });
    });

    if (previewNotice && previewNoticeClose) {
        previewNoticeClose.addEventListener("click", () => {
            previewNotice.classList.add("is-hidden");
        });
    }

    // 3. Close rendered Flask flash alert banners
    document.querySelectorAll(".flash-stack .alert-close").forEach((button) => {
        button.addEventListener("click", () => {
            const alertBox = button.closest(".alert");
            if (alertBox) {
                alertBox.remove();
            }
        });
    });
});
