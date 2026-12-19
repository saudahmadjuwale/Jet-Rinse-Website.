/* ==================================================
   JET & RINSE LTD
   PROJECT GALLERY CONTROLLER
   ================================================== */

"use strict";

(() => {

    function initialiseGallery(gallery) {

        if (gallery.dataset.galleryReady === "true") {
            return;
        }

        gallery.dataset.galleryReady = "true";

        const slides = Array.from(

            gallery.querySelectorAll(
                "[data-gallery-slide]"
            )

        );

        if (!slides.length) return;

        const previous = gallery.querySelector(
            "[data-gallery-prev]"
        );

        const next = gallery.querySelector(
            "[data-gallery-next]"
        );

        const counter = gallery.querySelector(
            "[data-gallery-counter]"
        );

        const dots = Array.from(

            gallery.querySelectorAll(
                "[data-gallery-dot]"
            )

        );

        const stage = gallery.querySelector(
            ".jr-gallery-stage"
        );

        let currentIndex = 0;


        /* ==========================================
           BEFORE AND AFTER SLIDERS
           ========================================== */

        gallery.querySelectorAll(
            "[data-compare]"
        ).forEach(comparison => {

            const range = comparison.querySelector(
                ".jr-compare-range"
            );

            if (!range) return;

            function updateComparison() {

                comparison.style.setProperty(

                    "--jr-compare-position",

                    `${range.value}%`

                );

                range.setAttribute(

                    "aria-valuetext",

                    `${range.value}% before, ` +
                    `${100 - Number(range.value)}% after`

                );

            }

            range.addEventListener(
                "input",
                updateComparison
            );

            updateComparison();

        });


        /* ==========================================
           DISPLAY SLIDE
           ========================================== */

        function showSlide(index) {

            currentIndex = Math.max(

                0,

                Math.min(
                    index,
                    slides.length - 1
                )

            );

            slides.forEach((slide, position) => {

                const active = (
                    position === currentIndex
                );

                slide.hidden = !active;

                if (!active) {

                    slide.querySelectorAll(
                        "video"
                    ).forEach(video => {

                        video.pause();

                    });

                }

            });

            dots.forEach((dot, position) => {

                const active = (
                    position === currentIndex
                );

                dot.classList.toggle(
                    "is-active",
                    active
                );

                dot.setAttribute(
                    "aria-current",
                    String(active)
                );

            });

            if (counter) {

                counter.textContent =
                    `${currentIndex + 1} / ${slides.length}`;

            }

            if (previous) {

                previous.disabled = (
                    currentIndex === 0
                );

            }

            if (next) {

                next.disabled = (
                    currentIndex === slides.length - 1
                );

            }

        }


        /* ==========================================
           BUTTON NAVIGATION
           ========================================== */

        previous?.addEventListener(
            "click",
            () => showSlide(currentIndex - 1)
        );

        next?.addEventListener(
            "click",
            () => showSlide(currentIndex + 1)
        );

        dots.forEach(dot => {

            dot.addEventListener("click", () => {

                showSlide(

                    Number(dot.dataset.galleryDot)

                );

            });

        });


        /* ==========================================
           MOBILE SWIPE

           Comparison sliders and video controls
           retain their own native interactions.
           ========================================== */

        let touchStart = null;

        stage?.addEventListener(

            "touchstart",

            event => {

                touchStart = null;

                if (event.touches.length !== 1) {
                    return;
                }

                if (

                    event.target.closest(

                        ".jr-compare, video, button, input"

                    )

                ) return;

                touchStart = {

                    x: event.touches[0].clientX,

                    y: event.touches[0].clientY,

                };

            },

            { passive: true }

        );

        stage?.addEventListener(

            "touchend",

            event => {

                if (!touchStart) return;

                const touch = event.changedTouches[0];

                const differenceX =
                    touchStart.x - touch.clientX;

                const differenceY =
                    touchStart.y - touch.clientY;

                touchStart = null;

                if (

                    Math.abs(differenceX) < 45

                    ||

                    Math.abs(differenceX)
                    <= Math.abs(differenceY) * 1.3

                ) return;

                if (differenceX > 0) {

                    showSlide(currentIndex + 1);

                } else {

                    showSlide(currentIndex - 1);

                }

            },

            { passive: true }

        );

        stage?.addEventListener(

            "touchcancel",

            () => {

                touchStart = null;

            },

            { passive: true }

        );


        /* Initial gallery state. */

        showSlide(0);

    }


    function init() {

        document.querySelectorAll(
            "[data-project-gallery]"
        ).forEach(initialiseGallery);

    }


    document.addEventListener(

        "jr:projects-updated",

        init

    );

    if (document.readyState === "loading") {

        document.addEventListener(
            "DOMContentLoaded",
            init,
            { once: true }
        );

    } else {

        init();

    }

})();