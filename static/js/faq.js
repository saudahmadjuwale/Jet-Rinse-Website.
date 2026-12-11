
/* ==================================================
   JET & RINSE
   FAQ Accordion Compatibility
   ================================================== */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const faqLists = document.querySelectorAll(
        ".jr-faq-list"
    );

    faqLists.forEach(list => {

        const items = Array.from(
            list.querySelectorAll(".jr-faq-item")
        );

        items.forEach(item => {

            item.addEventListener("toggle", () => {

                // Only respond when a question opens.

                if (!item.open) {
                    return;
                }

                // Close every other open question.

                items.forEach(otherItem => {

                    if (
                        otherItem !== item &&
                        otherItem.open
                    ) {

                        otherItem.open = false;

                    }

                });

            });

        });

    });

});
