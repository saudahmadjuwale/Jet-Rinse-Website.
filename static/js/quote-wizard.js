
/* ==================================================
   JET & RINSE
   Premium Quote Wizard
   Multi-Step Validation & Submission
   ================================================== */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    // ================================================
    // 01. FORM INITIALISATION
    // ================================================

    const form = document.getElementById("quote-form");

    if (!form) {
        return;
    }

    const steps = Array.from(
        form.querySelectorAll("[data-quote-step]")
    );

    const indicators = Array.from(
        document.querySelectorAll("[data-step-indicator]")
    );

    const progressFill = document.getElementById(
        "quote-progress-fill"
    );

    const stepCount = document.getElementById(
        "quote-step-count"
    );

    const stepError = document.getElementById(
        "quote-step-error"
    );

    const submitButton = document.getElementById(
        "quote-submit"
    );

    const submitText = document.getElementById(
        "quote-submit-text"
    );

    if (
        !steps.length ||
        !progressFill ||
        !stepCount ||
        !stepError ||
        !submitButton
    ) {
        return;
    }

    let currentStep = 0;

    let isSubmitting = false;

    const totalSteps = steps.length;

    const initiallyDisabled = submitButton.disabled;


    // ================================================
    // 02. CUSTOMER FORM FIELDS
    // ================================================

    const nameField = form.elements.namedItem(
        "full_name"
    );

    const phoneField = form.elements.namedItem(
        "phone"
    );

    const emailField = form.elements.namedItem(
        "email"
    );

    const postcodeField = form.elements.namedItem(
        "postcode"
    );

    const privacyField = form.elements.namedItem(
        "privacy_acknowledged"
    );

    if (
        !nameField ||
        !phoneField ||
        !emailField ||
        !postcodeField ||
        !privacyField
    ) {
        return;
    }


    // ================================================
    // 03. ERROR HANDLING
    // ================================================

    function clearError() {

        stepError.textContent = "";

        stepError.hidden = true;

    }


    function showError(message, field = null) {

        stepError.textContent = message;

        stepError.hidden = false;

        if (field) {

            field.classList.add("is-invalid");

            field.setAttribute(
                "aria-invalid",
                "true"
            );

            field.focus();

        }

        return false;

    }


    function clearFieldError(field) {

        field.classList.remove("is-invalid");

        field.removeAttribute("aria-invalid");

    }


    // ================================================
    // 04. UK PHONE VALIDATION
    // ================================================

    function validPhone(value) {

        let phone = value.replace(
            /[\s().-]/g,
            ""
        );

        if (phone.startsWith("0044")) {

            phone = "+44" + phone.slice(4);

        } else if (phone.startsWith("0")) {

            phone = "+44" + phone.slice(1);

        }

        return /^\+44[1-9]\d{8,9}$/.test(phone);

    }


    // ================================================
    // 05. UK POSTCODE VALIDATION
    // ================================================

    function validPostcode(value) {

        const postcode = value
            .toUpperCase()
            .replace(/\s+/g, "");

        return /^(?:GIR0AA|[A-Z]{1,2}\d[A-Z\d]?\d[A-Z]{2})$/
            .test(postcode);

    }


    // ================================================
    // 06. STEP VALIDATION
    // ================================================

    function validateStep(index) {

        clearError();

        const step = steps[index];

        if (!step) {
            return false;
        }

        const fields = step.querySelectorAll(
            "input, textarea, select"
        );


        // Native HTML validation

        for (const field of fields) {

            clearFieldError(field);

            if (!field.checkValidity()) {

                field.reportValidity();

                return showError(
                    field.validationMessage,
                    field
                );

            }

        }


        // --------------------------------------------
        // STEP 01 — CUSTOMER DETAILS
        // --------------------------------------------

        if (index === 0) {

            const name = nameField.value
                .trim()
                .replace(/\s+/g, " ");

            if (
                name.length < 2 ||
                !/\p{L}/u.test(name)
            ) {

                return showError(
                    "Please enter your full name.",
                    nameField
                );

            }

            if (!validPhone(phoneField.value)) {

                return showError(
                    "Please enter a valid UK phone number.",
                    phoneField
                );

            }

            if (!validPostcode(postcodeField.value)) {

                return showError(
                    "Please enter a valid UK postcode.",
                    postcodeField
                );

            }

        }


        // --------------------------------------------
        // STEP 02 — PROPERTY & SERVICE
        // --------------------------------------------

        if (index === 1) {

            const selectedService = form.querySelector(
                'input[name="service"]:checked'
            );

            if (!selectedService) {

                return showError(
                    "Please select a cleaning service."
                );

            }

            const messageField = form.elements.namedItem(
                "message"
            );

            if (
                messageField &&
                messageField.value.length > 2000
            ) {

                return showError(
                    "Your message must not exceed 2,000 characters.",
                    messageField
                );

            }

        }


        // --------------------------------------------
        // STEP 03 — PHOTOS & PRIVACY
        // --------------------------------------------

        if (index === 2) {

            const photoInput = document.getElementById(
                "quote-photos"
            );

            if (photoInput && photoInput.files) {

                const files = Array.from(
                    photoInput.files
                );

                const MIB = 1024 * 1024;

                if (files.length > 5) {

                    return showError(
                        "You can upload a maximum of 5 photographs."
                    );

                }

                const totalSize = files.reduce(
                    (total, file) => total + file.size,
                    0
                );

                if (totalSize > 30 * MIB) {

                    return showError(
                        "The combined photographs must not exceed 30 MiB."
                    );

                }

                for (const file of files) {

                    if (file.size === 0) {

                        return showError(
                            "One of your selected photographs is empty."
                        );

                    }

                    if (file.size > 10 * MIB) {

                        return showError(
                            "Each photograph must be 10 MiB or smaller."
                        );

                    }

                }

            }

            if (!privacyField.checked) {

                return showError(
                    "Please acknowledge our privacy policy.",
                    privacyField
                );

            }

        }

        return true;

    }


    // ================================================
    // 07. LIVE ENQUIRY REVIEW
    // ================================================

    function updateReview() {

        const selectedService = form.querySelector(
            'input[name="service"]:checked'
        );

        let serviceName = "Not selected";

        if (selectedService) {

            const serviceLabel = selectedService.closest(
                ".quote-service-option"
            );

            if (serviceLabel) {

                const label = serviceLabel.querySelector(
                    ".quote-service-name"
                );

                if (label) {

                    serviceName = label.textContent.trim();

                }

            }

        }

        const reviewData = {

            "quote-review-name":
                nameField.value.trim(),

            "quote-review-phone":
                phoneField.value.trim(),

            "quote-review-email":
                emailField.value.trim(),

            "quote-review-postcode":
                postcodeField.value.trim().toUpperCase(),

            "quote-review-service":
                serviceName,

        };

        for (const [id, value] of Object.entries(reviewData)) {

            const element = document.getElementById(id);

            if (element) {

                element.textContent = value || "—";

            }

        }

    }


    // ================================================
    // 08. UPDATE PROGRESS INDICATORS
    // ================================================

    function updateProgress() {

        indicators.forEach((indicator, index) => {

            indicator.classList.toggle(
                "is-active",
                index === currentStep
            );

            indicator.classList.toggle(
                "is-complete",
                index < currentStep
            );

            const circle = indicator.querySelector(
                ".quote-step-circle"
            );

            if (circle) {

                circle.textContent =
                    index < currentStep
                    ? "✓"
                    : String(index + 1);

            }

            if (index === currentStep) {

                indicator.setAttribute(
                    "aria-current",
                    "step"
                );

            } else {

                indicator.removeAttribute(
                    "aria-current"
                );

            }

        });


        const percentage = (
            (currentStep + 1) / totalSteps
        ) * 100;

        progressFill.style.width = `${percentage}%`;

        progressFill.setAttribute(
            "aria-valuenow",
            String(currentStep + 1)
        );

        stepCount.textContent =
            `Step ${currentStep + 1} of ${totalSteps}`;

    }


    // ================================================
    // 09. SHOW ACTIVE STEP
    // ================================================

    function showStep(index, moveFocus = true) {

        if (
            index < 0 ||
            index >= totalSteps
        ) {
            return;
        }

        currentStep = index;

        clearError();


        // Hide inactive steps without disabling
        // or removing their form fields.

        steps.forEach((step, stepIndex) => {

            step.hidden = stepIndex !== currentStep;

        });


        updateProgress();


        // Refresh the customer summary.

        if (currentStep === totalSteps - 1) {

            updateReview();

        }


        // Accessibility and viewport positioning.

        if (moveFocus) {

            const heading = steps[currentStep].querySelector(
                "h3"
            );

            if (heading) {

                heading.focus({
                    preventScroll: true
                });

                const bounds = heading.getBoundingClientRect();

                const panel = form.closest(
                    ".quote-form-panel"
                );

                const header = document.querySelector(
                    "header"
                );

                const headerHeight = header
                    ? header.getBoundingClientRect().height
                    : 0;

                const safeTop = Math.max(
                    headerHeight + 16,
                    16
                );

                if (
                    bounds.top < safeTop ||
                    bounds.bottom > window.innerHeight
                ) {

                    if (panel) {

                        const panelTop =
                            panel.getBoundingClientRect().top +
                            window.scrollY;

                        window.scrollTo({

                            top: Math.max(
                                0,
                                panelTop - safeTop
                            ),

                            behavior: "auto"

                        });

                    }

                }

            }

        }

    }


    // ================================================
    // 10. CONTINUE BUTTONS
    // ================================================

    form.querySelectorAll("[data-quote-next]")
        .forEach(button => {

            button.addEventListener("click", () => {

                if (isSubmitting) {
                    return;
                }

                if (!validateStep(currentStep)) {
                    return;
                }

                showStep(currentStep + 1);

            });

        });


    // ================================================
    // 11. BACK BUTTONS
    // ================================================

    form.querySelectorAll("[data-quote-back]")
        .forEach(button => {

            button.addEventListener("click", () => {

                if (isSubmitting) {
                    return;
                }

                showStep(currentStep - 1);

            });

        });


    // ================================================
    // 12. EDIT CUSTOMER DETAILS
    // ================================================

    form.querySelectorAll("[data-quote-edit]")
        .forEach(button => {

            button.addEventListener("click", () => {

                if (isSubmitting) {
                    return;
                }

                const target = Number(
                    button.dataset.quoteEdit
                );

                if (
                    Number.isInteger(target) &&
                    target >= 0 &&
                    target < currentStep
                ) {

                    showStep(target);

                }

            });

        });


    // ================================================
    // 13. CLEAR ERRORS WHILE EDITING
    // ================================================

    form.addEventListener("input", event => {

        clearFieldError(event.target);

        clearError();

    });


    form.addEventListener("change", event => {

        clearFieldError(event.target);

        clearError();

    });


    // ================================================
    // 14. PREVENT EARLY ENTER-KEY SUBMISSION
    // ================================================

    form.addEventListener("keydown", event => {

        if (
            event.key !== "Enter" ||
            event.isComposing ||
            event.target.tagName === "TEXTAREA" ||
            event.target.tagName === "BUTTON" ||
            event.target.tagName === "A" ||
            event.target.type === "file" ||
            event.target.type === "checkbox" ||
            event.target.type === "radio"
        ) {

            return;

        }

        if (isSubmitting) {

            event.preventDefault();

            return;

        }

        if (currentStep < totalSteps - 1) {

            event.preventDefault();

            if (validateStep(currentStep)) {

                showStep(currentStep + 1);

            }

        }

    });


    // ================================================
    // 15. SUBMISSION LOADING STATE
    // ================================================

    function enableLoadingState() {

        isSubmitting = true;

        submitButton.disabled = true;

        submitButton.classList.add(
            "is-submitting"
        );

        form.setAttribute(
            "aria-busy",
            "true"
        );


        // Disable navigation buttons only.
        // Never disable customer input fields.

        form.querySelectorAll(
            "[data-quote-next], " +
            "[data-quote-back], " +
            "[data-quote-edit]"
        ).forEach(button => {

            button.disabled = true;

        });


        if (submitText) {

            submitText.textContent =
                "Sending your enquiry...";

        }

    }


    // ================================================
    // 16. RESTORE SUBMISSION CONTROLS
    // ================================================

    function disableLoadingState() {

        isSubmitting = false;

        submitButton.disabled = initiallyDisabled;

        submitButton.classList.remove(
            "is-submitting"
        );

        form.removeAttribute(
            "aria-busy"
        );

        form.querySelectorAll(
            "[data-quote-next], " +
            "[data-quote-back], " +
            "[data-quote-edit]"
        ).forEach(button => {

            button.disabled = false;

        });

        if (submitText) {

            submitText.textContent =
                "Request my free quote";

        }

    }


    // ================================================
    // 17. FINAL SUBMISSION GUARD
    // ================================================

    // Custom validation reveals hidden steps
    // before focusing invalid fields.

    form.noValidate = true;

    form.addEventListener("submit", event => {


        // Prevent incomplete or repeated submissions.

        if (
            currentStep !== totalSteps - 1 ||
            submitButton.disabled ||
            isSubmitting
        ) {

            event.preventDefault();

            return;

        }


        // Validate every step again.

        for (
            let index = 0;
            index < totalSteps;
            index++
        ) {

            showStep(index, false);

            if (!validateStep(index)) {

                event.preventDefault();

                return;

            }

        }


        // Check that a submission token exists.

        const submissionToken = form.elements.namedItem(
            "submission_token"
        );

        if (
            !submissionToken ||
            !submissionToken.value
        ) {

            event.preventDefault();

            showError(
                "Your enquiry session is missing. " +
                "Please refresh the page and try again."
            );

            return;

        }


        // Return to final step.

        showStep(
            totalSteps - 1,
            false
        );


        // Show loading state and prevent double clicks.

        enableLoadingState();


        // Allow native multipart form submission.
        // Django performs independent server validation.

    });


    // ================================================
    // 18. BROWSER BACK BUTTON RECOVERY
    // ================================================

    window.addEventListener("pageshow", event => {

        if (event.persisted) {

            disableLoadingState();

        }

    });


    // ================================================
    // 19. FORM RESET
    // ================================================

    form.addEventListener("reset", () => {

        disableLoadingState();

        requestAnimationFrame(() => {

            showStep(0, false);

        });

    });


    // ================================================
    // 20. INITIALISE WIZARD
    // ================================================

    // If Django returns validation errors,
    // automatically reveal the first affected step.

    const firstErrorStep = steps.findIndex(step =>

        step.querySelector(
            '.quote-field-error, [aria-invalid="true"]'
        )

    );

    showStep(

        firstErrorStep >= 0
            ? firstErrorStep
            : 0,

        false

    );

});
