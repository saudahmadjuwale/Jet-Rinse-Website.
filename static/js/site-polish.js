/* ==================================================
   JET & RINSE LTD
   SIGNATURE WEBSITE EXPERIENCE — V7.1
   ================================================== */

"use strict";

(() => {

    function init() {

        const root = document.documentElement;

        // Prevent duplicate animation engines.
        if (root.dataset.jrV7Initialised === "true") return;

        root.dataset.jrV7Initialised = "true";

        const header = document.querySelector(
            "#site-header, .site-header"
        );

        const home = document.body.classList.contains(
            "homepage"
        );

        const reducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        );


        /* ==========================================
           01. ANIMATION SETTINGS
           ========================================== */

        const MOTION = {
            initialDelay: 300,
            stagger: 250,
            boxDuration: 100,
            contentDuration: 250,
            innerDelay: 150,
            innerStagger: 120,
            maxStagger: 200,
            distance: 10
        };

        const STORY = {
            lineDuration: 350,
            pauseAfterStep: 20,
            pauseAfterLine: 0,
            finalPause: 0
        };

        const EASING =
            "cubic-bezier(0.42, 0, 0.58, 1)";


        /* ==========================================
           02. SECTION IDENTIFICATION
           ========================================== */

        function getSectionKind(section) {

            if (section.dataset.jrKind) {
                return section.dataset.jrKind;
            }

            const key = (
                section.id + " " + section.className
            ).toLowerCase();

            if (/hero/.test(key)) return "hero";
            if (/trust/.test(key)) return "trust";
            if (/quote/.test(key)) return "quote";
            if (/faq/.test(key)) return "faq";
            if (/service/.test(key)) return "services";
            if (/about|why/.test(key)) return "about";
            if (/portfolio|our.work|gallery/.test(key)) return "work";
            if (/process|how.it.works/.test(key)) return "process";
            if (/review|testimonial/.test(key)) return "reviews";
            if (/area|coverage/.test(key)) return "areas";

            return "other";

        }

        const sections = home

            ? Array.from(
                document.querySelectorAll("section")
            ).filter(section =>

                !section.closest("header, footer") &&

                !section.parentElement.closest("section")

            )

            : [];

        sections.forEach(section => {

            section.dataset.jrSection = "";

            section.dataset.jrKind =
                getSectionKind(section);

        });


        /* ==========================================
           03. HEADER AND NAVIGATION
           ========================================== */

        let headerHeight = 0;

        let frame = 0;

        const navigation = [];

        if (header && home) {

            header.querySelectorAll("nav a[href]")
                .forEach(link => {

                    if (link.closest(".btn")) return;

                    let url;

                    try {

                        url = new URL(link.href);

                    } catch {

                        return;

                    }

                    if (
                        url.origin !== location.origin ||
                        url.pathname !== location.pathname
                    ) return;

                    let target;

                    if (url.hash) {

                        try {

                            target = document.getElementById(
                                decodeURIComponent(
                                    url.hash.slice(1)
                                )
                            );

                        } catch {

                            return;

                        }

                    } else if (!url.search) {

                        target = sections.find(section =>

                            section.dataset.jrKind === "hero"

                        );

                    }

                    if (!target) return;

                    link.dataset.jrNav = "";

                    link.classList.add("jr-motion-nav");

                    navigation.push({ link, target });

                });

        }


        function updateNavigation() {

            if (!navigation.length) return;

            const marker = headerHeight + Math.min(

                140,

                Math.max(
                    35,
                    (innerHeight - headerHeight) * 0.22
                )

            );

            const targets = [

                ...new Set(
                    navigation.map(item => item.target)
                )

            ].sort((a, b) =>

                a.getBoundingClientRect().top -
                b.getBoundingClientRect().top

            );

            let activeTarget = targets[0];

            for (const target of targets) {

                if (
                    target.getBoundingClientRect().top
                    <= marker
                ) {

                    activeTarget = target;

                }

            }

            const quote = document.getElementById("quote");

            if (
                quote &&
                quote.getBoundingClientRect().top <= marker
            ) {

                activeTarget = null;

            }

            navigation.forEach(({ link, target }) => {

                const active = target === activeTarget;

                link.classList.toggle("active", active);

                link.classList.toggle("is-active", active);

                if (active) {

                    link.setAttribute(

                        "aria-current",

                        target.dataset.jrKind === "hero"
                            ? "page"
                            : "location"

                    );

                } else {

                    link.removeAttribute("aria-current");

                }

            });

        }


        /* ==========================================
           04. WHATSAPP PROTECTION
           ========================================== */

        const whatsapp = Array.from(

            document.querySelectorAll(
                'a[href*="wa.me/"],' +
                'a[href*="api.whatsapp.com/"]'
            )

        ).find(element =>

            getComputedStyle(element).position === "fixed"

        );

        if (whatsapp) {

            whatsapp.dataset.jrWhatsapp = "";

        }

        function updateWhatsapp() {

            if (!whatsapp) return;

            const panel = document.querySelector(
                ".quote-form-panel"
            );

            const rect = panel?.getBoundingClientRect();

            const overlap = Boolean(

                rect &&
                rect.bottom > innerHeight - 100 &&
                rect.top < innerHeight &&
                rect.right > innerWidth - 100

            );

            whatsapp.classList.toggle(
                "jr-wa-docked", overlap
            );

            whatsapp.classList.toggle(
                "jr-wa-over-form", overlap
            );

        }


        /* ==========================================
           05. VIEWPORT MANAGEMENT
           ========================================== */

        function updateViewport() {

            frame = 0;

            updateNavigation();

            updateWhatsapp();

        }

        function scheduleUpdate() {

            if (!frame) {

                frame = requestAnimationFrame(
                    updateViewport
                );

            }

        }

        function measureHeader() {

            headerHeight = header

                ? Math.ceil(
                    header.getBoundingClientRect().height
                )

                : 0;

            root.style.setProperty(

                "--jr-header-height",

                `${headerHeight}px`

            );

            scheduleUpdate();

        }

        measureHeader();

        if (header && "ResizeObserver" in window) {

            new ResizeObserver(
                measureHeader
            ).observe(header);

        }

        window.addEventListener(
            "resize", measureHeader, { passive: true }
        );

        window.addEventListener(
            "scroll", scheduleUpdate, { passive: true }
        );

        window.addEventListener(
            "hashchange", scheduleUpdate
        );


        /* ==========================================
           06. SMOOTH ANCHOR NAVIGATION
           ========================================== */

        if (home) {

            document.addEventListener("click", event => {

                if (

                    event.defaultPrevented ||
                    event.button !== 0 ||
                    event.ctrlKey ||
                    event.metaKey ||
                    event.shiftKey ||
                    event.altKey

                ) return;

                const link = event.target.closest("a[href]");

                if (

                    !link ||
                    link.hasAttribute("download") ||
                    (link.target && link.target !== "_self")

                ) return;

                let url;

                try {

                    url = new URL(link.href);

                } catch {

                    return;

                }

                if (

                    url.origin !== location.origin ||
                    url.pathname !== location.pathname ||
                    url.search !== location.search ||
                    !url.hash

                ) return;

                let target;

                try {

                    target = document.getElementById(

                        decodeURIComponent(
                            url.hash.slice(1)
                        )

                    );

                } catch {

                    return;

                }

                if (!target) return;

                event.preventDefault();

                if (location.hash !== url.hash) {

                    history.pushState(null, "", url.hash);

                }

                window.scrollTo({

                    top: Math.max(

                        0,

                        target.getBoundingClientRect().top +
                        window.scrollY -
                        headerHeight -
                        12

                    ),

                    behavior: reducedMotion.matches
                        ? "instant"
                        : "smooth"

                });

            });

        }


        /* ==========================================
           07. MOTION SUPPORT
           ========================================== */

        if (

            !home ||
            reducedMotion.matches ||
            !("IntersectionObserver" in window) ||
            !("animate" in Element.prototype)

        ) return;


        /* ==========================================
           08. ANIMATION SELECTORS
           ========================================== */

        const BOX_SELECTOR = [

            ".service-card",

            ".work-card",
            ".portfolio-card",
            ".work-card-image",
            ".work-card-footer",
            ".work-empty-state",

            ".review-card",
            ".reviews-card",
            ".review-placeholder",

            ".process-card",
            ".process-icon",

            ".area-card",
            ".coverage-card",
            ".area-row",
            ".area-item",

            ".feature-card",
            ".trust-card",
            ".benefit-card",

            ".jr-faq-contact",
            ".jr-faq-item",

            ".quote-form-panel",
            ".quote-contact",
            ".quote-review",

            "[data-jr-box]",

            "article"

        ].join(",");


        const ATOMIC_SELECTOR = [

            "h1", "h2", "h3", "h4", "h5", "h6",

            "p",
            "a",
            "button",
            "label",
            "summary",
            "small",
            "svg",
            "blockquote",
            "address",

            "input:not([type='hidden'])",
            "textarea",
            "select",

            ".eyebrow",
            ".hero-eyebrow",
            ".hero-badge",
            ".section-eyebrow",
            ".section-kicker",

            ".process-number",
            ".process-action-note",

            ".work-service-label",
            ".work-card-meta",
            ".work-media-type",
            ".work-card-link",
            ".work-demo-notice",
            ".work-empty-icon",
            ".work-filter",
            ".work-results",

            ".service-card-badge",
            ".service-card-category",

            ".area-icon",

            ".jr-faq-eyebrow",
            ".jr-faq-contact-icon",
            ".jr-faq-contact-label",

            ".quote-field",
            ".quote-wizard-header",
            ".quote-service-fieldset",
            ".quote-upload-field",
            ".quote-privacy",
            ".quote-step-reassurance",
            ".quote-error-summary",

            "[data-jr-content]"

        ].join(",");


        const PROTECTED_SELECTOR = [

            "header",
            "footer",
            "script",
            "style",
            "noscript",
            "template",

            "[hidden]",
            "[data-jr-no-motion]",
            "[data-jr-whatsapp]",

            ".quote-honeypot",

            "input[type='hidden']"

        ].join(",");


        /* ==========================================
           09. ANIMATION STATE
           ========================================== */

        const records = new Map();

        const roots = [];

        const animations = new Map();

        let enabled = true;

        let observer = null;

        let processObserver = null;

        let storyTrack = null;


        function wait(milliseconds) {

            if (milliseconds <= 0) {

                return Promise.resolve();

            }

            return new Promise(resolve =>

                setTimeout(resolve, milliseconds)

            );

        }


        /* ==========================================
           10. REGISTER ELEMENTS
           ========================================== */

        function register(element, type, parent) {

            if (records.has(element)) {

                return records.get(element);

            }

            const record = {

                element,
                type,
                parent,

                children: [],

                state: "pending",

                section: element.closest("section"),

                promise: null

            };

            records.set(element, record);

            if (parent) {

                parent.children.push(record);

            } else {

                roots.push(record);

            }

            element.classList.remove(

                "jr-v6-pending",
                "jr-v6-content",
                "jr-v6-container",
                "jr-v6-media"

            );

            element.classList.add("jr-v7-pending");

            element.dataset.jrMotion = "pending";

            return record;

        }


        /* ==========================================
           11. BUILD ANIMATION HIERARCHY
           ========================================== */

        function collect(container, parent = null) {

            for (const element of container.children) {

                if (
                    element.closest(PROTECTED_SELECTOR)
                ) continue;

                const style = getComputedStyle(element);

                const rect =
                    element.getBoundingClientRect();

                if (

                    style.display === "none" ||
                    style.visibility === "hidden" ||
                    !rect.width ||
                    !rect.height

                ) continue;


                // Reveal the outer container first.

                if (element.matches(BOX_SELECTOR)) {

                    const record = register(

                        element,

                        "box",

                        parent

                    );

                    collect(element, record);

                    continue;

                }


                // Photography uses opacity only.

                if (
                    element.matches("img, video, picture")
                ) {

                    register(

                        element,

                        "media",

                        parent

                    );

                    continue;

                }


                // Keep functional content together.

                if (element.matches(ATOMIC_SELECTOR)) {

                    register(

                        element,

                        "content",

                        parent

                    );

                    continue;

                }


                const nested = element.querySelector(

                    BOX_SELECTOR + "," +

                    ATOMIC_SELECTOR +

                    ",img,video,picture"

                );


                const directText = Array.from(

                    element.childNodes

                ).some(node =>

                    node.nodeType === Node.TEXT_NODE &&

                    node.textContent.trim()

                );


                if (!nested && directText) {

                    register(

                        element,

                        "content",

                        parent

                    );

                    continue;

                }


                collect(element, parent);

            }

        }


        /* ==========================================
           12. COMPLETE ANIMATION
           ========================================== */

        function finish(record) {

            record.state = "complete";

            record.element.classList.remove(

                "jr-v7-pending",

                "jr-v7-running"

            );

            record.element.dataset.jrMotion = "complete";

            const animation = animations.get(
                record.element
            );

            if (animation) {

                animation.cancel();

                animations.delete(record.element);

            }

        }


        function revealImmediately(record) {

            finish(record);

            record.children.forEach(
                revealImmediately
            );

            if (
                record.element.matches(".process-card")
            ) {

                record.element.dataset.jrStoryComplete =
                    "true";

            }

        }


        /* ==========================================
           13. PLAY AN INDIVIDUAL ANIMATION

           The element stays invisible until
           its animation is ready to start.
           ========================================== */

        async function play(record) {

            if (record.promise) {

                return record.promise;

            }

            if (record.state === "complete") return;


            record.promise = (async () => {

                if (

                    !enabled ||

                    reducedMotion.matches

                ) {

                    revealImmediately(record);

                    return;

                }


                const element = record.element;

                const rect =
                    element.getBoundingClientRect();


                if (

                    rect.bottom <= headerHeight ||

                    element.closest("[hidden]")

                ) {

                    revealImmediately(record);

                    return;

                }


                const duration = record.type === "box"

                    ? MOTION.boxDuration

                    : MOTION.contentDuration;


                const distance = record.type === "media"

                    ? 0

                    : MOTION.distance;


                record.state = "running";

                element.dataset.jrMotion = "running";


                // Prevent existing CSS transitions
                // from competing with the entrance.

                element.classList.add("jr-v7-running");


                let animation;

                try {

                    // Prepare the animation before
                    // removing the invisible state.

                    const keyframes = record.type === "media"

                        ? [

                            { opacity: 0 },

                            { opacity: 1 }

                        ]

                        : [

                            {
                                opacity: 0,
                                translate: `0 ${distance}px`
                            },

                            {
                                opacity: 1,
                                translate: "0 0"
                            }

                        ];


                    animation = element.animate(

                        keyframes,

                        {

                            duration,

                            easing: EASING,

                            fill: "both"

                        }

                    );


                    animations.set(element, animation);


                    // Only reveal once the animation
                    // has already been prepared.

                    element.classList.remove(
                        "jr-v7-pending"
                    );


                    await animation.finished;

                } catch (error) {

                    revealImmediately(record);

                    return;

                }


                if (record.state === "complete") return;


                finish(record);


                if (record.children.length) {

                    await wait(MOTION.innerDelay);


                    await Promise.all(

                        record.children.map(

                            async (child, index) => {

                                await wait(

                                    Math.min(

                                        index * MOTION.innerStagger,

                                        MOTION.maxStagger

                                    )

                                );

                                await play(child);

                            }

                        )

                    );

                }


                // A process card is fully complete
                // only after all of its children finish.

                if (
                    element.matches(".process-card")
                ) {

                    element.dataset.jrStoryComplete =
                        "true";

                }

            })();


            return record.promise;

        }


        /* ==========================================
           14. PROCESS TIMELINE
           ========================================== */

        const processSection = document.querySelector(
            "#how-it-works"
        );

        const processGrid = processSection?.querySelector(
            ".process-grid"
        );

        const desktop = window.matchMedia(
            "(min-width: 901px)"
        );

        let storyStarted = false;

        let storyFinished = false;

        let processCards = [];

        let processEnding = [];

        const storyRecords = new Set();


        /* ==========================================
           15. PROCESS CONNECTOR CONTROL
           ========================================== */

        function setLine(progress) {

            if (!storyTrack) return;

            storyTrack.style.setProperty(

                "--jr-line-hidden",

                `${100 - progress}%`

            );

        }


        function finishStory() {

            storyFinished = true;

            processObserver?.disconnect();

            processCards.forEach(revealImmediately);

            processEnding.forEach(revealImmediately);

            if (storyTrack) {

                storyTrack.classList.remove(
                    "jr-story-track"
                );

                storyTrack.style.removeProperty(
                    "--jr-line-hidden"
                );

                storyTrack.style.removeProperty(
                    "--jr-line-duration"
                );

            }

        }


        function storyShouldStop() {

            return (

                !enabled ||

                storyFinished ||

                reducedMotion.matches ||

                !desktop.matches ||

                (

                    storyTrack &&

                    storyTrack.getBoundingClientRect()
                        .bottom <= headerHeight

                )

            );

        }


        /* ==========================================
           16. STRICT PROCESS STORY SEQUENCE
           ========================================== */

        async function playProcessStory() {

            if (storyStarted || storyFinished) return;

            storyStarted = true;


            try {

                await wait(MOTION.initialDelay);


                for (

                    let index = 0;

                    index < processCards.length;

                    index++

                ) {


                    if (storyShouldStop()) {

                        finishStory();

                        return;

                    }


                    // Reveal the complete current step.

                    await play(processCards[index]);


                    await wait(STORY.pauseAfterStep);


                    if (storyShouldStop()) {

                        finishStory();

                        return;

                    }


                    // Draw the next connector segment.

                    if (
                        index < processCards.length - 1
                    ) {

                        const progress =

                            ((index + 1) /
                            (processCards.length - 1))
                            * 100;


                        setLine(progress);


                        await wait(STORY.lineDuration);


                        await wait(STORY.pauseAfterLine);

                    }

                }


                await wait(STORY.finalPause);


                if (storyShouldStop()) {

                    finishStory();

                    return;

                }


                // Reveal the final call to action.

                await Promise.all(

                    processEnding.map(

                        async (record, index) => {

                            await wait(
                                index * MOTION.stagger
                            );

                            await play(record);

                        }

                    )

                );


                setLine(100);

                storyFinished = true;


            } catch (error) {

                console.error(

                    "Process animation:",

                    error

                );

                finishStory();

            }

        }


        /* ==========================================
           17. GLOBAL MOTION SAFETY
           ========================================== */

        function stopMotion() {

            enabled = false;

            observer?.disconnect();

            processObserver?.disconnect();


            records.forEach(record => {

                revealImmediately(record);

            });


            finishStory();


            root.classList.remove(
                "jr-motion-ready"
            );

        }


        /* ==========================================
           18. INITIALISE ANIMATION ENGINE
           ========================================== */

        try {

            // Register all elements before hiding them.

            sections.forEach(section => {

                collect(section);

            });


            // Initialise the exact process timeline.

            if (processGrid && desktop.matches) {

                processCards = Array.from(

                    processGrid.querySelectorAll(
                        ":scope > .process-card"
                    )

                ).map(element =>

                    records.get(element)

                ).filter(Boolean);


                if (processCards.length === 4) {

                    storyTrack = processGrid;


                    processEnding = roots.filter(

                        record => Boolean(

                            record.element.closest(
                                ".process-action"
                            )

                        )

                    );


                    processCards.forEach(record =>

                        storyRecords.add(record)

                    );


                    processEnding.forEach(record =>

                        storyRecords.add(record)

                    );


                    storyTrack.classList.add(
                        "jr-story-track"
                    );


                    storyTrack.style.setProperty(

                        "--jr-line-duration",

                        `${STORY.lineDuration}ms`

                    );


                    setLine(0);

                }

            }


            // Synchronise connector timing globally.

            root.style.setProperty(

                "--jr-line-duration",

                `${STORY.lineDuration}ms`

            );


            // Activate the matching CSS invisible state.

            root.classList.add("jr-motion-ready");


            /* Ordinary section observer. */

            observer = new IntersectionObserver(

                entries => {

                    const visible = entries.filter(

                        entry => entry.isIntersecting

                    );


                    visible.sort((a, b) =>

                        a.target.compareDocumentPosition(
                            b.target
                        ) & Node.DOCUMENT_POSITION_FOLLOWING

                            ? -1

                            : 1

                    );


                    const counts = new Map();


                    visible.forEach(entry => {

                        const record = records.get(
                            entry.target
                        );


                        if (

                            !record ||

                            record.state !== "pending"

                        ) return;


                        observer.unobserve(
                            entry.target
                        );


                        record.state = "scheduled";


                        const index = counts.get(
                            record.section
                        ) || 0;


                        counts.set(

                            record.section,

                            index + 1

                        );


                        const delay =

                            MOTION.initialDelay +

                            Math.min(

                                index * MOTION.stagger,

                                MOTION.maxStagger

                            );


                        setTimeout(() => {

                            play(record).catch(() => {

                                revealImmediately(record);

                            });

                        }, delay);

                    });

                },

                {

                    threshold: 0,

                    rootMargin:
                        `-${headerHeight}px 0px 0px 0px`

                }

            );


            roots.forEach(record => {

                // Process cards have their own controller.

                if (storyRecords.has(record)) return;


                const rect = record.element
                    .getBoundingClientRect();


                if (rect.bottom <= headerHeight) {

                    revealImmediately(record);

                    return;

                }


                observer.observe(record.element);

            });


            /* Dedicated process observer. */

            if (storyTrack) {

                if (

                    storyTrack.getBoundingClientRect()
                        .bottom <= headerHeight

                ) {

                    finishStory();

                } else {

                    processObserver =
                        new IntersectionObserver(

                            entries => {

                                if (

                                    entries.some(
                                        entry =>
                                            entry.isIntersecting
                                    )

                                ) {

                                    processObserver.disconnect();

                                    playProcessStory();

                                }

                            },

                            {

                                threshold: 0,

                                rootMargin:
                                    `-${headerHeight}px 0px 0px 0px`

                            }

                        );


                    processObserver.observe(
                        storyTrack
                    );

                }

            }


        } catch (error) {

            console.error(

                "Jet & Rinse motion:",

                error

            );

            stopMotion();

        }


        /* ==========================================
           19. SCROLL AND RESIZE PROTECTION
           ========================================== */

        window.addEventListener(

            "scroll",

            () => {

                if (

                    storyTrack &&

                    !storyFinished &&

                    storyTrack.getBoundingClientRect()
                        .bottom <= headerHeight

                ) {

                    finishStory();

                }

            },

            { passive: true }

        );


        desktop.addEventListener?.(

            "change",

            () => {

                if (storyTrack && !desktop.matches) {

                    finishStory();

                }

            }

        );


        /* ==========================================
           20. QUOTE FORM PROTECTION
           ========================================== */

        const quoteForm =
            document.getElementById("quote-form");


        if (quoteForm) {

            function revealQuote() {

                records.forEach(record => {

                    if (

                        record.element.closest(
                            ".quote-section"
                        )

                    ) {

                        revealImmediately(record);

                    }

                });

            }


            quoteForm.addEventListener(

                "focusin",

                revealQuote,

                { once: true }

            );


            quoteForm.addEventListener(

                "pointerdown",

                revealQuote,

                { once: true }

            );


            if (

                quoteForm.querySelector(

                    ".quote-field-error," +

                    ".quote-error-summary:not([hidden])"

                )

            ) {

                revealQuote();

            }

        }


        /* ==========================================
           21. ACCESSIBILITY
           ========================================== */

        reducedMotion.addEventListener?.(

            "change",

            event => {

                if (event.matches) stopMotion();

            }

        );


        document.addEventListener(

            "keydown",

            event => {

                if (event.key === "Tab") {

                    stopMotion();

                }

            }

        );


        window.addEventListener(

            "beforeprint",

            stopMotion

        );

    }


    /* ==============================================
       22. INITIALISATION
       ============================================== */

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