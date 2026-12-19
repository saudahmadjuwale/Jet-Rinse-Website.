/* ==================================================
   JET & RINSE LTD
   SIGNATURE MOTION SYSTEM — V7.3

   Performance optimisations:
   - Batch DOM measurements and modifications
   - Prioritise homepage hero rendering
   - Reduce forced reflows
   - Consolidate viewport updates
   - Preserve existing animation timings
   ================================================== */

"use strict";

(() => {

    function init() {

        const root = document.documentElement;
        const body = document.body;

        if (root.dataset.jrV7Initialised === "true") return;

        root.dataset.jrV7Initialised = "true";

        const header = document.querySelector(
            "#site-header, .site-header"
        );

        const home = body.classList.contains("homepage");

        const dedicatedPage = body.matches(
            ".jr-service-page, " +
            ".jr-work-page, " +
            ".jr-project-page"
        );

        const legalPage = body.classList.contains(
            "jr-legal-page"
        );

        const motionEnabledPage =
            (home || dedicatedPage) && !legalPage;

        const reducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        );


        /* ==========================================
           01. CENTRAL ANIMATION SETTINGS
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

        const sections = home

            ? Array.from(
                document.querySelectorAll("section")
            ).filter(section =>

                !section.closest(
                    "header, footer, [data-jr-no-motion]"
                ) &&

                !section.parentElement.closest("section")

            )

            : dedicatedPage

                ? Array.from(
                    document.querySelectorAll(
                        "#main-content [data-jr-motion-section]"
                    )
                ).filter(section =>

                    !section.closest("[data-jr-no-motion]") &&

                    !section.parentElement.closest(
                        "[data-jr-motion-section]"
                    )

                )

                : [];


        const heroSection = home

            ? sections.find(section =>

                section.dataset.jrKind === "hero" ||

                /hero/i.test(
                    section.id + " " + section.className
                )

            )

            : null;


        /* ==========================================
           03. SHARED VIEWPORT STATE
           ========================================== */

        let headerHeight = header

            ? Math.ceil(
                header.getBoundingClientRect().height
            )

            : 0;

        let frame = 0;

        let headerDirty = false;

        let activeTarget;

        let lastWhatsappOverlap = null;

        let viewportMotionCheck = null;

        const navigation = [];

        let navigationTargets = [];

        const quote = document.getElementById("quote");

        const quotePanel = document.querySelector(
            ".quote-form-panel"
        );

        root.style.setProperty(
            "--jr-header-height",
            `${headerHeight}px`
        );


        /* ==========================================
           04. HEADER NAVIGATION
           ========================================== */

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

                        target = heroSection;

                    }

                    if (!target) return;

                    link.dataset.jrNav = "";

                    link.classList.add("jr-motion-nav");

                    navigation.push({
                        link,
                        target
                    });

                });

            navigationTargets = [

                ...new Set(
                    navigation.map(item => item.target)
                )

            ];

        }


        /*
           Read navigation measurements once per frame.

           Do not change DOM classes during measurements.
        */

        function readNavigation() {

            if (!navigationTargets.length) {
                return undefined;
            }

            const marker = headerHeight + Math.min(
                140,
                Math.max(
                    35,
                    (innerHeight - headerHeight) * 0.22
                )
            );

            const positions = navigationTargets.map(
                target => ({

                    target,

                    top: target.getBoundingClientRect().top

                })
            );

            positions.sort((a, b) => a.top - b.top);

            let current = positions[0].target;

            for (const item of positions) {

                if (item.top <= marker) {

                    current = item.target;

                }

            }

            if (
                quote &&
                quote.getBoundingClientRect().top <= marker
            ) {

                current = null;

            }

            return current;

        }


        function writeNavigation(nextTarget) {

            if (

                nextTarget === undefined ||

                nextTarget === activeTarget

            ) return;

            activeTarget = nextTarget;

            navigation.forEach(({ link, target }) => {

                const active = target === activeTarget;

                link.classList.toggle("active", active);

                link.classList.toggle("is-active", active);

                if (active) {

                    link.setAttribute(
                        "aria-current",
                        target === heroSection
                            ? "page"
                            : "location"
                    );

                } else {

                    link.removeAttribute("aria-current");

                }

            });

        }


        /* ==========================================
           05. FLOATING WHATSAPP PROTECTION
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


        function readWhatsapp() {

            if (!whatsapp || !quotePanel) return false;

            const rect = quotePanel.getBoundingClientRect();

            return (

                rect.bottom > innerHeight - 100 &&

                rect.top < innerHeight &&

                rect.right > innerWidth - 100

            );

        }


        function writeWhatsapp(overlap) {

            if (
                !whatsapp ||
                overlap === lastWhatsappOverlap
            ) return;

            lastWhatsappOverlap = overlap;

            whatsapp.classList.toggle(
                "jr-wa-docked",
                overlap
            );

            whatsapp.classList.toggle(
                "jr-wa-over-form",
                overlap
            );

        }


        /* ==========================================
           06. OPTIMISED VIEWPORT UPDATES

           Read first, write afterwards.
           ========================================== */

        function updateViewport() {

            frame = 0;

            let headerChanged = false;


            // READ PHASE

            if (headerDirty) {

                headerDirty = false;

                const newHeight = header

                    ? Math.ceil(
                        header.getBoundingClientRect().height
                    )

                    : 0;

                headerChanged = newHeight !== headerHeight;

                headerHeight = newHeight;

            }

            const nextTarget = readNavigation();

            const overlap = readWhatsapp();

            const motionAction = viewportMotionCheck
                ? viewportMotionCheck()
                : null;


            // WRITE PHASE

            if (headerChanged) {

                root.style.setProperty(
                    "--jr-header-height",
                    `${headerHeight}px`
                );

            }

            writeNavigation(nextTarget);

            writeWhatsapp(overlap);

            if (motionAction) motionAction();

        }


        function scheduleUpdate() {

            if (frame) return;

            frame = requestAnimationFrame(updateViewport);

        }


        function scheduleHeaderMeasurement() {

            headerDirty = true;

            scheduleUpdate();

        }


        if (header && "ResizeObserver" in window) {

            const headerObserver = new ResizeObserver(
                scheduleHeaderMeasurement
            );

            headerObserver.observe(header);

        }


        window.addEventListener(
            "resize",
            scheduleHeaderMeasurement,
            { passive: true }
        );

        window.addEventListener(
            "scroll",
            scheduleUpdate,
            { passive: true }
        );

        window.addEventListener(
            "hashchange",
            scheduleUpdate
        );

        scheduleUpdate();


        /* ==========================================
           07. SMOOTH ANCHOR NAVIGATION
           ========================================== */

        if (home || dedicatedPage || legalPage) {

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

                const top = Math.max(

                    0,

                    target.getBoundingClientRect().top +

                    window.scrollY -

                    headerHeight -

                    12

                );

                if (location.hash !== url.hash) {

                    history.pushState(null, "", url.hash);

                }

                window.scrollTo({

                    top,

                    behavior: reducedMotion.matches
                        ? "instant"
                        : "smooth"

                });

            });

        }


        /* ==========================================
           08. MOTION SUPPORT
           ========================================== */

        if (

            !motionEnabledPage ||

            !sections.length ||

            reducedMotion.matches ||

            !("IntersectionObserver" in window) ||

            !("animate" in Element.prototype)

        ) return;


        /* ==========================================
           09. CENTRAL SELECTORS
           ========================================== */

        const baseBoxSelectors = [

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

        ];


        const dedicatedBoxSelectors = [

            ".jr-service-frame",
            ".jr-service-highlight",
            ".jr-service-feature",
            ".jr-service-feature-icon",
            ".jr-service-step",

            ".jr-inner-contact",
            ".jr-inner-contact-icon",
            ".jr-inner-final-cta",

            ".jr-work-hero-panel",
            ".jr-work-filter-panel",
            ".jr-work-empty",

            ".jr-project-detail-media",
            ".jr-project-info-card",
            ".jr-project-contact-card",
            ".jr-project-contact-icon",
            ".jr-project-explore"

        ];


        const BOX_SELECTOR = [

            ...baseBoxSelectors,

            ...(dedicatedPage
                ? dedicatedBoxSelectors
                : [])

        ].join(",");


        const baseAtomicSelectors = [

            "h1", "h2", "h3",
            "h4", "h5", "h6",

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

        ];


        const dedicatedAtomicSelectors = [

            ".jr-inner-breadcrumb",
            ".jr-inner-kicker",
            ".jr-inner-number",
            ".jr-inner-coverage",

            ".jr-service-image-label",
            ".jr-step-number",

            ".jr-work-panel-label",
            ".jr-work-panel-divider",
            ".jr-work-panel-location",
            ".jr-work-project-count",
            ".jr-work-filter-heading",
            ".jr-work-empty-icon",

            ".jr-project-small-label",
            ".jr-project-media-count",
            ".jr-project-status",
            ".jr-project-fact",
            ".jr-project-category",
            ".jr-project-gallery-note"

        ];


        const ATOMIC_SELECTOR = [

            ...baseAtomicSelectors,

            ...(dedicatedPage
                ? dedicatedAtomicSelectors
                : [])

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

            "input[type='hidden']",

            ...(dedicatedPage
                ? [".jr-work-panel-overlay"]
                : [])

        ].join(",");


        const MEDIA_SELECTOR =
            "img, video, picture";


        const NESTED_SELECTOR = [

            BOX_SELECTOR,

            ATOMIC_SELECTOR,

            MEDIA_SELECTOR,

            "[data-project-gallery]"

        ].join(",");


        /* ==========================================
           10. PRIORITISE CRITICAL HERO CONTENT

           The homepage LCP image and H1 must
           never wait for entrance animations.
           ========================================== */

        const criticalElements = new Set();

        const criticalAncestors = new Set();

        if (heroSection) {

            heroSection.querySelectorAll(
                "h1, img, picture"
            ).forEach(element => {

                criticalElements.add(element);

                let parent = element.parentElement;

                while (parent && parent !== heroSection) {

                    criticalAncestors.add(parent);

                    parent = parent.parentElement;

                }

            });

        }


        /* ==========================================
           11. ANIMATION STATE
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
           12. REGISTER ELEMENTS

           IMPORTANT:
           Registration no longer changes DOM classes.
           ========================================== */

        function register(
            element,
            type,
            parent,
            section,
            rect
        ) {

            if (records.has(element)) {

                return records.get(element);

            }

            const record = {

                element,

                type,

                parent,

                section,

                initialBottom: rect.bottom,

                children: [],

                state: "pending",

                promise: null

            };

            records.set(element, record);

            if (parent) {

                parent.children.push(record);

            } else {

                roots.push(record);

            }

            return record;

        }


        /* ==========================================
           13. BUILD ANIMATION HIERARCHY

           MEASUREMENT PHASE ONLY

           No class changes.
           No inline style changes.
           No animation creation.
           ========================================== */

        function collect(
            container,
            section,
            parent = null
        ) {

            for (const element of container.children) {

                if (
                    element.matches(PROTECTED_SELECTOR)
                ) continue;


                /*
                   Keep critical hero content
                   visible from the first render.
                */

                if (criticalElements.has(element)) {

                    continue;

                }


                /*
                   Skip animation on ancestors of
                   critical content, but inspect their
                   other children.
                */

                if (criticalAncestors.has(element)) {

                    collect(element, section, parent);

                    continue;

                }


                const style = getComputedStyle(element);

                if (

                    style.display === "none" ||

                    style.visibility === "hidden" ||

                    style.visibility === "collapse"

                ) continue;


                let type = null;

                if (

                    element.matches(
                        "[data-project-gallery]"
                    )

                ) {

                    type = "media";

                } else if (
                    element.matches(BOX_SELECTOR)
                ) {

                    type = "box";

                } else if (
                    element.matches(MEDIA_SELECTOR)
                ) {

                    type = "media";

                } else if (
                    element.matches(ATOMIC_SELECTOR)
                ) {

                    type = "content";

                } else {

                    const directText = Array.from(
                        element.childNodes
                    ).some(node =>

                        node.nodeType === Node.TEXT_NODE &&

                        node.textContent.trim()

                    );

                    if (
                        directText &&
                        !element.querySelector(
                            NESTED_SELECTOR
                        )
                    ) {

                        type = "content";

                    }

                }


                /*
                   Structural wrappers do not need
                   unnecessary geometry measurements.
                */

                if (!type) {

                    collect(element, section, parent);

                    continue;

                }


                const rect =
                    element.getBoundingClientRect();

                if (!rect.width || !rect.height) {

                    continue;

                }


                const record = register(

                    element,

                    type,

                    parent,

                    section,

                    rect

                );


                if (type === "box") {

                    collect(element, section, record);

                }

            }

        }


        /* ==========================================
           14. APPLY INITIAL STATES

           All DOM modifications happen after
           the complete measurement phase.
           ========================================== */

        function prepareElements() {

            records.forEach(record => {

                const element = record.element;

                element.classList.remove(

                    "jr-v6-pending",

                    "jr-v6-content",

                    "jr-v6-container",

                    "jr-v6-media"

                );

                element.classList.add(
                    "jr-v7-pending"
                );

                element.dataset.jrMotion = "pending";

            });

        }


        /* ==========================================
           15. COMPLETE ANIMATION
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
           16. PLAY INDIVIDUAL ANIMATION

           No repeated layout measurements
           for every nested animation.
           ========================================== */

        async function play(record) {

            if (record.promise) {

                return record.promise;

            }

            if (record.state === "complete") return;


            record.promise = (async () => {

                const element = record.element;

                if (

                    !enabled ||

                    reducedMotion.matches ||

                    !element.isConnected ||

                    element.closest("[hidden]")

                ) {

                    revealImmediately(record);

                    return;

                }


                /*
                   Protect AJAX-replaced content
                   from old scheduled animations.
                */

                if (
                    !element.classList.contains(
                        "jr-v7-pending"
                    )
                ) {

                    revealImmediately(record);

                    return;

                }


                const duration = record.type === "box"

                    ? MOTION.boxDuration

                    : MOTION.contentDuration;


                const keyframes = record.type === "media"

                    ? [

                        { opacity: 0 },

                        { opacity: 1 }

                    ]

                    : [

                        {

                            opacity: 0,

                            translate:
                                `0 ${MOTION.distance}px`

                        },

                        {

                            opacity: 1,

                            translate: "0 0"

                        }

                    ];


                record.state = "running";

                element.dataset.jrMotion = "running";

                element.classList.add(
                    "jr-v7-running"
                );


                try {

                    const animation = element.animate(

                        keyframes,

                        {

                            duration,

                            easing: EASING,

                            fill: "both"

                        }

                    );

                    animations.set(element, animation);

                    element.classList.remove(
                        "jr-v7-pending"
                    );

                    await animation.finished;

                } catch {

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

                                        index *
                                        MOTION.innerStagger,

                                        MOTION.maxStagger

                                    )

                                );

                                await play(child);

                            }

                        )

                    );

                }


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
           17. HOMEPAGE PROCESS TIMELINE
           ========================================== */

        const processSection = home

            ? document.querySelector("#how-it-works")

            : null;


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
           18. STRICT PROCESS STORY SEQUENCE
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


                    // Reveal the entire current step.

                    await play(processCards[index]);

                    await wait(STORY.pauseAfterStep);


                    if (storyShouldStop()) {

                        finishStory();

                        return;

                    }


                    // Reveal the next connector segment.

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


                // Final call to action appears last.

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
           19. GLOBAL MOTION SAFETY
           ========================================== */

        function stopMotion() {

            enabled = false;

            observer?.disconnect();

            processObserver?.disconnect();

            roots.forEach(revealImmediately);

            finishStory();

            root.classList.remove(
                "jr-motion-ready"
            );

        }


        /* ==========================================
           20. INITIALISE OPTIMISED ENGINE
           ========================================== */

        try {

            /*
               PHASE A:
               Collect all animation measurements.
            */

            sections.forEach(section => {

                collect(section, section);

            });


            const initialProcessBottom = processGrid

                ? processGrid.getBoundingClientRect().bottom

                : 0;


            /*
               PHASE B:
               Prepare process records.
            */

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

                }

            }


            /*
               PHASE C:
               Apply DOM modifications together.
            */

            prepareElements();


            root.style.setProperty(

                "--jr-line-duration",

                `${STORY.lineDuration}ms`

            );


            if (storyTrack) {

                storyTrack.classList.add(
                    "jr-story-track"
                );

                storyTrack.style.setProperty(

                    "--jr-line-duration",

                    `${STORY.lineDuration}ms`

                );

                setLine(0);

            }


            root.classList.add("jr-motion-ready");


            /* ======================================
               SHARED INTERSECTION OBSERVER
               ====================================== */

            observer = new IntersectionObserver(

                entries => {

                    const visible = [];

                    const skipped = [];


                    /*
                       IntersectionObserver already
                       supplies element geometry.

                       No extra getBoundingClientRect().
                    */

                    for (const entry of entries) {

                        const record = records.get(
                            entry.target
                        );

                        if (

                            !record ||

                            record.state !== "pending"

                        ) continue;


                        if (entry.isIntersecting) {

                            visible.push(record);

                        } else if (

                            entry.boundingClientRect.bottom

                            <= headerHeight

                        ) {

                            skipped.push(record);

                        }

                    }


                    skipped.forEach(record => {

                        observer.unobserve(
                            record.element
                        );

                        revealImmediately(record);

                    });


                    visible.sort((a, b) =>

                        a.element.compareDocumentPosition(
                            b.element
                        ) & Node.DOCUMENT_POSITION_FOLLOWING

                            ? -1

                            : 1

                    );


                    const counts = new Map();


                    visible.forEach(record => {

                        observer.unobserve(
                            record.element
                        );

                        record.state = "scheduled";


                        const index =
                            counts.get(record.section) || 0;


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

                        `-${Math.min(

                            headerHeight,

                            Math.max(
                                0,
                                innerHeight - 1
                            )

                        )}px 0px 0px 0px`

                }

            );


            /*
               Use previously measured geometry
               instead of measuring every root again.
            */

            roots.forEach(record => {

                if (storyRecords.has(record)) return;

                if (
                    record.initialBottom <= headerHeight
                ) {

                    revealImmediately(record);

                    return;

                }

                observer.observe(record.element);

            });


            /* ======================================
               PROCESS STORY OBSERVER
               ====================================== */

            if (storyTrack) {

                if (

                    initialProcessBottom <= headerHeight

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

                                    `-${Math.min(

                                        headerHeight,

                                        Math.max(
                                            0,
                                            innerHeight - 1
                                        )

                                    )}px 0px 0px 0px`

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
           21. VIEWPORT MOTION PROTECTION

           Reuse the shared viewport frame.
           ========================================== */

        viewportMotionCheck = () => {

            if (

                !enabled ||

                !storyTrack ||

                storyFinished

            ) return null;


            const passed =

                storyTrack.getBoundingClientRect()
                    .bottom <= headerHeight;


            return passed ? finishStory : null;

        };


        desktop.addEventListener?.(

            "change",

            () => {

                if (storyTrack && !desktop.matches) {

                    finishStory();

                }

            }

        );


        /*
           After rapid scrolling, reveal any skipped
           elements in one batched operation.
        */

        let scrollTimer = null;

        window.addEventListener(

            "scroll",

            () => {

                if (!enabled) return;

                clearTimeout(scrollTimer);

                scrollTimer = setTimeout(() => {

                    if (!enabled) return;

                    const skipped = roots.filter(record =>

                        !storyRecords.has(record) &&

                        record.state === "pending" &&

                        record.element.isConnected &&

                        record.element
                            .getBoundingClientRect()
                            .bottom <= headerHeight

                    );


                    skipped.forEach(record => {

                        observer?.unobserve(
                            record.element
                        );

                        revealImmediately(record);

                    });

                }, 150);

            },

            { passive: true }

        );


        /* ==========================================
           22. QUOTE FORM PROTECTION
           ========================================== */

        const quoteForm =
            document.getElementById("quote-form");


        if (quoteForm) {

            function revealQuote() {

                roots.forEach(record => {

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
           23. AJAX PORTFOLIO PROTECTION
           ========================================== */

        document.addEventListener(

            "jr:projects-updated",

            () => {

                /*
                   Remove old detached records from
                   the observer before new content
                   is displayed.
                */

                roots.forEach(record => {

                    if (!record.element.isConnected) {

                        observer?.unobserve(
                            record.element
                        );

                        revealImmediately(record);

                    }

                });

                scheduleUpdate();

            }

        );


        /* ==========================================
           24. ACCESSIBILITY AND RESTORATION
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


        window.addEventListener(

            "pageshow",

            event => {

                if (event.persisted) {

                    stopMotion();

                    scheduleHeaderMeasurement();

                }

            }

        );

    }


    /* ==============================================
       25. INITIALISATION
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

/* ==================================================
   END — SIGNATURE MOTION SYSTEM V7.3
   ================================================== */