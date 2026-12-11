
/* ==================================================
   JET & RINSE
   Copy Enquiry Reference
   ================================================== */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const copyButton = document.getElementById(
        "jr-copy-reference"
    );

    const reference = document.getElementById(
        "jr-reference-value"
    );

    const status = document.getElementById(
        "jr-copy-status"
    );

    if (!copyButton || !reference || !status) {
        return;
    }

    if (!navigator.clipboard || !window.isSecureContext) {
        return;
    }

    copyButton.hidden = false;

    let resetTimer;

    copyButton.addEventListener("click", async () => {

        try {

            await navigator.clipboard.writeText(
                reference.textContent.trim()
            );

            status.textContent =
                "Reference copied successfully.";

            clearTimeout(resetTimer);

            resetTimer = setTimeout(() => {

                status.textContent =
                    "Keep this reference for future conversations.";

            }, 3000);

        } catch (error) {

            status.textContent =
                "Please select and copy your reference manually.";

        }

    });

});
