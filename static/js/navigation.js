"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const toggle = document.getElementById(
        "mobile-menu-toggle"
    );

    const navigation = document.getElementById(
        "main-navigation"
    );

    const header = document.getElementById(
        "site-header"
    );

    if (!toggle || !navigation || !header) {
        return;
    }


    const desktopScreen = window.matchMedia(
        "(min-width: 1001px)"
    );


    function openMenu() {

        navigation.classList.add("is-open");

        toggle.classList.add("is-active");

        toggle.setAttribute(
            "aria-expanded",
            "true"
        );

        toggle.setAttribute(
            "aria-label",
            "Close navigation"
        );

    }


    function closeMenu(returnFocus = false) {

        navigation.classList.remove("is-open");

        toggle.classList.remove("is-active");

        toggle.setAttribute(
            "aria-expanded",
            "false"
        );

        toggle.setAttribute(
            "aria-label",
            "Open navigation"
        );

        if (returnFocus) {
            toggle.focus();
        }

    }


    toggle.addEventListener("click", () => {

        const isOpen = navigation.classList.contains(
            "is-open"
        );

        if (isOpen) {

            closeMenu();

        } else {

            openMenu();

        }

    });


    navigation.querySelectorAll("a").forEach((link) => {

        link.addEventListener("click", () => {

            if (!desktopScreen.matches) {
                closeMenu();
            }

        });

    });


    document.addEventListener("keydown", (event) => {

        if (
            event.key === "Escape" &&
            navigation.classList.contains("is-open")
        ) {

            closeMenu(true);

        }

    });


    document.addEventListener("click", (event) => {

        if (
            navigation.classList.contains("is-open") &&
            !header.contains(event.target)
        ) {

            closeMenu();

        }

    });


    desktopScreen.addEventListener("change", () => {

        if (desktopScreen.matches) {

            closeMenu();

        }

    });

});