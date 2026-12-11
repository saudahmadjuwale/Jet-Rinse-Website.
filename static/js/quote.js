
"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("quote-form");

    if (!form) {
        return;
    }


    // ================================================
    // CONFIGURATION
    // ================================================

    const MIB = 1024 * 1024;

    const MAX_FILES = 5;

    const MAX_FILE_SIZE = 10 * MIB;

    const MAX_TOTAL_SIZE = 30 * MIB;

    const ALLOWED_EXTENSIONS = [
        "jpg",
        "jpeg",
        "png",
        "webp"
    ];


    // ================================================
    // ELEMENTS
    // ================================================

    const input = document.getElementById(
        "quote-photos"
    );

    const dropzone = document.getElementById(
        "quote-dropzone"
    );

    const previews = document.getElementById(
        "quote-photo-previews"
    );

    const errorMessage = document.getElementById(
        "quote-upload-error"
    );

    const summary = document.getElementById(
        "quote-upload-summary"
    );

    const photoCount = document.getElementById(
        "quote-photo-count"
    );

    const uploadSize = document.getElementById(
        "quote-upload-size"
    );

    const progress = document.getElementById(
        "quote-upload-progress"
    );

    const message = document.getElementById(
        "quote-message"
    );

    const characterCount = document.getElementById(
        "quote-character-count"
    );


    // ================================================
    // CHARACTER COUNTER
    // ================================================

    if (message && characterCount) {

        const updateCharacterCount = () => {

            characterCount.textContent =
                `${message.value.length} / 2000`;

        };

        message.addEventListener(
            "input",
            updateCharacterCount
        );

        updateCharacterCount();

    }


    // ================================================
    // UPLOAD INITIALISATION
    // ================================================

    if (
        !input ||
        !dropzone ||
        !previews ||
        !errorMessage ||
        !summary ||
        !photoCount ||
        !uploadSize ||
        !progress
    ) {
        return;
    }

    let selectedFiles = [];

    let previewUrls = [];


    // Fall back to native file selection on browsers
    // that cannot programmatically update FileList.

    try {

        const testTransfer = new DataTransfer();

        input.files = testTransfer.files;

    } catch (error) {

        return;

    }


    // ================================================
    // HELPER FUNCTIONS
    // ================================================

    function showError(message) {

        errorMessage.textContent = message;

        errorMessage.hidden = false;

    }


    function clearError() {

        errorMessage.textContent = "";

        errorMessage.hidden = true;

    }


    function getTotalSize(files) {

        return files.reduce(
            (total, file) => total + file.size,
            0
        );

    }


    function getExtension(filename) {

        return filename
            .split(".")
            .pop()
            .toLowerCase();

    }


    function isDuplicate(file) {

        return selectedFiles.some(existing =>

            existing.name === file.name &&

            existing.size === file.size &&

            existing.lastModified === file.lastModified

        );

    }


    // ================================================
    // VALIDATE SELECTED PHOTOS
    // ================================================

    function validateFile(file) {

        const extension = getExtension(file.name);

        if (!ALLOWED_EXTENSIONS.includes(extension)) {

            return (
                `${file.name}: Please select a ` +
                `JPEG, PNG or WebP image.`
            );

        }

        if (file.size === 0) {

            return `${file.name}: This file is empty.`;

        }

        if (file.size > MAX_FILE_SIZE) {

            return (
                `${file.name}: Each photo must ` +
                `be 10 MiB or smaller.`
            );

        }

        return null;

    }


    // ================================================
    // UPDATE ACTUAL FORM FILE INPUT
    // ================================================

    function syncFileInput() {

        const transfer = new DataTransfer();

        selectedFiles.forEach(file => {

            transfer.items.add(file);

        });

        input.files = transfer.files;

    }


    // ================================================
    // UPDATE STORAGE INDICATOR
    // ================================================

    function updateSummary() {

        const totalBytes = getTotalSize(
            selectedFiles
        );

        const totalMiB = totalBytes / MIB;

        summary.hidden = selectedFiles.length === 0;

        photoCount.textContent =
            `${selectedFiles.length} of ${MAX_FILES} photos`;

        uploadSize.textContent =
            `${totalMiB.toFixed(2)} / 30 MiB`;

        progress.value = totalMiB;

    }


    // ================================================
    // RELEASE OLD PREVIEW URLS
    // ================================================

    function releasePreviewUrls() {

        previewUrls.forEach(url => {

            URL.revokeObjectURL(url);

        });

        previewUrls = [];

    }


    // ================================================
    // REMOVE INDIVIDUAL PHOTO
    // ================================================

    function removePhoto(index) {

        selectedFiles.splice(index, 1);

        clearError();

        syncFileInput();

        renderPreviews();

        updateSummary();

        input.focus();

    }


    // ================================================
    // RENDER PHOTO PREVIEWS
    // ================================================

    function renderPreviews() {

        releasePreviewUrls();

        previews.replaceChildren();

        selectedFiles.forEach((file, index) => {

            const preview = document.createElement(
                "div"
            );

            preview.className = "quote-photo-preview";


            // Local preview URL. No file is uploaded.

            const url = URL.createObjectURL(file);

            previewUrls.push(url);


            const image = document.createElement(
                "img"
            );

            image.src = url;

            image.alt = `Selected photo ${index + 1}`;

            image.decoding = "async";


            // Handle files that cannot be previewed.

            image.addEventListener("error", () => {

                image.hidden = true;

            });


            const name = document.createElement(
                "span"
            );

            name.className = "quote-photo-name";

            name.textContent = file.name;

            name.title = file.name;


            const removeButton = document.createElement(
                "button"
            );

            removeButton.type = "button";

            removeButton.className =
                "quote-photo-remove";

            removeButton.textContent = "×";

            removeButton.setAttribute(
                "aria-label",
                `Remove ${file.name}`
            );

            removeButton.addEventListener(
                "click",
                () => removePhoto(index)
            );


            preview.append(
                image,
                removeButton,
                name
            );

            previews.appendChild(preview);

        });

    }


    // ================================================
    // ADD FILES
    // ================================================

    function addFiles(files) {

        clearError();

        const errors = [];

        for (const file of files) {

            const validationError = validateFile(file);

            if (validationError) {

                errors.push(validationError);

                continue;

            }

            if (isDuplicate(file)) {

                continue;

            }

            if (selectedFiles.length >= MAX_FILES) {

                errors.push(
                    "You can select up to 5 photographs."
                );

                break;

            }

            const nextTotal =

                getTotalSize(selectedFiles) + file.size;

            if (nextTotal > MAX_TOTAL_SIZE) {

                errors.push(
                    "The combined photos must not " +
                    "exceed 30 MiB."
                );

                continue;

            }

            selectedFiles.push(file);

        }

        syncFileInput();

        renderPreviews();

        updateSummary();

        if (errors.length > 0) {

            showError(
                [...new Set(errors)].join(" ")
            );

        }

    }


    // ================================================
    // STANDARD FILE BROWSER
    // ================================================

    input.addEventListener("change", () => {

        const files = Array.from(input.files);

        addFiles(files);

    });


    // ================================================
    // DRAG AND DROP
    // ================================================

    dropzone.addEventListener(
        "dragover",
        event => {

            event.preventDefault();

            dropzone.classList.add(
                "is-dragging"
            );

        }
    );


    dropzone.addEventListener(
        "dragleave",
        event => {

            if (
                event.relatedTarget &&
                dropzone.contains(event.relatedTarget)
            ) {
                return;
            }

            dropzone.classList.remove(
                "is-dragging"
            );

        }
    );


    dropzone.addEventListener(
        "drop",
        event => {

            event.preventDefault();

            dropzone.classList.remove(
                "is-dragging"
            );

            if (!event.dataTransfer) {

                return;

            }

            addFiles(
                Array.from(event.dataTransfer.files)
            );

        }
    );


    // ================================================
    // FORM RESET
    // ================================================

    form.addEventListener("reset", () => {

        selectedFiles = [];

        releasePreviewUrls();

        previews.replaceChildren();

        summary.hidden = true;

        clearError();

        photoCount.textContent = "0 of 5 photos";

        uploadSize.textContent = "0 / 30 MiB";

        progress.value = 0;

        if (characterCount) {

            requestAnimationFrame(() => {

                characterCount.textContent =
                    `${message.value.length} / 2000`;

            });

        }

    });

});
