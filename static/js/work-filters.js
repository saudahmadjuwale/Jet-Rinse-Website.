/* ==================================================
   JET & RINSE LTD
   AJAX PORTFOLIO FILTERING
   ================================================== */

"use strict";

(() => {

    function init() {

        if (!document.body.classList.contains("jr-work-page")) {
            return;
        }

        const collection = document.getElementById("work-gallery");

        if (!collection) return;

        const filters = collection.querySelector(".jr-work-filters");

        const count = collection.querySelector(".jr-work-project-count");

        const panel = collection.querySelector(".jr-work-filter-panel");

        let results = collection.querySelector(
            ".jr-work-results, .jr-work-empty"
        );

        if (!filters || !count || !panel || !results) return;

        let controller = null;

        let requestNumber = 0;

        const cache = new Map();

        const reducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        );


        /* ACCESSIBLE FILTER STATUS */

        const status = document.createElement("p");

        status.className = "jr-work-filter-status";

        status.setAttribute("role", "status");

        status.setAttribute("aria-live", "polite");

        panel.insertAdjacentElement("afterend", status);


        function getCategory(url) {

            return url.searchParams.get("service") || "";

        }


        function setActive(category) {

            filters.querySelectorAll(".work-filter")
                .forEach(link => {

                    const url = new URL(link.href);

                    const active = getCategory(url) === category;

                    link.classList.toggle("is-active", active);

                    if (active) {

                        link.setAttribute("aria-current", "true");

                    } else {

                        link.removeAttribute("aria-current");

                    }

                });

        }


        function pauseVideos(container) {

            container.querySelectorAll("video")
                .forEach(video => video.pause());

        }


        function revealContent(container) {

            const selector = ".jr-v7-pending, .jr-v7-running";

            const elements = [
                container,
                ...container.querySelectorAll(selector)
            ];

            elements.forEach(element => {

                if (!element.matches(selector)) return;

                element.getAnimations?.().forEach(animation => {

                    animation.cancel();

                });

                element.classList.remove(
                    "jr-v7-pending",
                    "jr-v7-running"
                );

            });

        }


        /* CACHE THE INITIAL SERVER-RENDERED COLLECTION */

        let currentCategory = getCategory(
            new URL(window.location.href)
        );

        cache.set(currentCategory, {

            results,

            countHTML: count.innerHTML

        });


        /* LOAD FILTERED PROJECTS */

        async function applyFilter(url, updateHistory = true) {

            const category = getCategory(url);

            const requestId = ++requestNumber;

            controller?.abort();

            controller = new AbortController();

            setActive(category);

            collection.setAttribute("aria-busy", "true");

            results.classList.add("jr-work-filtering");

            status.textContent = "Updating projects...";


            try {

                let entry = cache.get(category);


                /* Request the category only when needed. */

                if (!entry) {

                    const response = await fetch(url.href, {

                        method: "GET",

                        credentials: "same-origin",

                        signal: controller.signal

                    });

                    if (!response.ok) {

                        throw new Error(
                            "Unable to load projects."
                        );

                    }

                    const html = await response.text();

                    const page = new DOMParser().parseFromString(
                        html,
                        "text/html"
                    );

                    const newResults = page.querySelector(

                        "#work-gallery .jr-work-results, " +

                        "#work-gallery .jr-work-empty"

                    );

                    const newCount = page.querySelector(
                        "#work-gallery .jr-work-project-count"
                    );

                    if (!newResults || !newCount) {

                        throw new Error(
                            "Invalid project collection response."
                        );

                    }

                    entry = {

                        results: document.importNode(
                            newResults,
                            true
                        ),

                        countHTML: newCount.innerHTML

                    };

                    if (requestId !== requestNumber) return;

                    cache.set(category, entry);

                }


                if (requestId !== requestNumber) return;


                /* Replace only the project results. */

                pauseVideos(results);

                revealContent(results);

                results.classList.remove("jr-work-filtering");

                if (results !== entry.results) {

                    results.replaceWith(entry.results);

                    results = entry.results;

                }

                revealContent(results);

                count.innerHTML = entry.countHTML;

                revealContent(count);

                currentCategory = category;

                setActive(category);


                /* Initialise newly inserted interactive galleries. */

                document.dispatchEvent(

                    new CustomEvent("jr:projects-updated", {

                        detail: {
                            container: results
                        }

                    })

                );


                /* Lightweight result transition. */

                if (

                    !reducedMotion.matches &&

                    typeof results.animate === "function"

                ) {

                    results.animate(

                        [

                            {
                                opacity: 0,
                                translate: "0 10px"
                            },

                            {
                                opacity: 1,
                                translate: "0 0"
                            }

                        ],

                        {

                            duration: 250,

                            easing:
                                "cubic-bezier(0.42, 0, 0.58, 1)"

                        }

                    );

                }


                /* Update the URL without navigating. */

                if (updateHistory) {

                    const destination =
                        url.pathname + url.search + url.hash;

                    const current =
                        location.pathname +
                        location.search +
                        location.hash;

                    if (destination !== current) {

                        history.pushState(
                            null,
                            "",
                            destination
                        );

                    }

                }

                status.textContent = "";

            } catch (error) {

                if (

                    error.name === "AbortError" ||

                    requestId !== requestNumber

                ) return;

                console.error(
                    "Jet & Rinse portfolio:",
                    error
                );

                setActive(currentCategory);

                status.textContent =

                    "Unable to update projects. Please try again.";

            } finally {

                if (requestId === requestNumber) {

                    results.classList.remove(
                        "jr-work-filtering"
                    );

                    collection.removeAttribute("aria-busy");

                }

            }

        }


        /* INTERCEPT FILTER LINKS */

        filters.addEventListener("click", event => {

            const link = event.target.closest(".work-filter");

            if (

                !link ||

                event.defaultPrevented ||

                event.button !== 0 ||

                event.ctrlKey ||

                event.metaKey ||

                event.shiftKey ||

                event.altKey

            ) return;

            const url = new URL(link.href);

            if (

                url.origin !== location.origin ||

                url.pathname !== location.pathname

            ) return;

            event.preventDefault();

            applyFilter(url);

        });


        /* BROWSER BACK AND FORWARD SUPPORT */

        window.addEventListener("popstate", () => {

            applyFilter(
                new URL(window.location.href),
                false
            );

        });

    }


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