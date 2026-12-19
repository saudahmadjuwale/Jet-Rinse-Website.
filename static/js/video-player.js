/* ==================================================
   JET & RINSE LTD
   SIGNATURE VIDEO PLAYER — V1
   ================================================== */

"use strict";

(() => {

    function initialisePlayer(player) {

        if (
            player.dataset.playerReady === "true"
        ) return;


        /* ==========================================
           01. PLAYER ELEMENTS
           ========================================== */

        const video = player.querySelector(
            "[data-video-element]"
        );

        const controls = player.querySelector(
            "[data-video-controls]"
        );

        const bigPlay = player.querySelector(
            "[data-video-big-play]"
        );

        const brand = player.querySelector(
            "[data-video-brand]"
        );

        const toggle = player.querySelector(
            "[data-video-toggle]"
        );

        const mute = player.querySelector(
            "[data-video-mute]"
        );

        const progress = player.querySelector(
            "[data-video-progress]"
        );

        const currentTime = player.querySelector(
            "[data-video-current]"
        );

        const durationTime = player.querySelector(
            "[data-video-duration]"
        );

        const speed = player.querySelector(
            "[data-video-speed]"
        );

        const fullscreen = player.querySelector(
            "[data-video-fullscreen]"
        );

        const status = player.querySelector(
            "[data-video-status]"
        );


        if (
            !video ||
            !controls ||
            !bigPlay ||
            !brand ||
            !toggle ||
            !mute ||
            !progress ||
            !currentTime ||
            !durationTime ||
            !speed ||
            !fullscreen ||
            !status
        ) return;


        player.dataset.playerReady = "true";


        let statusTimer = null;


        /* ==========================================
           02. FORMAT PLAYBACK TIME
           ========================================== */

        function formatTime(seconds) {

            if (
                !Number.isFinite(seconds) ||
                seconds < 0
            ) {

                return "0:00";

            }

            const total = Math.floor(seconds);

            const hours = Math.floor(
                total / 3600
            );

            const minutes = Math.floor(
                (total % 3600) / 60
            );

            const remaining = String(
                total % 60
            ).padStart(2, "0");

            if (hours > 0) {

                return (

                    `${hours}:` +

                    `${String(minutes).padStart(2, "0")}:` +

                    remaining

                );

            }

            return `${minutes}:${remaining}`;

        }


        /* ==========================================
           03. STATUS MESSAGE
           ========================================== */

        function showStatus(message) {

            clearTimeout(statusTimer);

            status.textContent = message;

            status.hidden = false;

            statusTimer = setTimeout(() => {

                status.hidden = true;

            }, 3500);

        }


        /* ==========================================
           04. PLAYBACK STATE
           ========================================== */

        function syncPlayback() {

            const playing = (

                !video.paused &&

                !video.ended

            );

            player.classList.toggle(

                "is-playing",

                playing

            );

            toggle.setAttribute(

                "aria-label",

                playing

                    ? "Pause video"

                    : "Play video"

            );

            toggle.title = playing

                ? "Pause"

                : "Play";


            if (
                playing &&
                document.activeElement === bigPlay
            ) {

                toggle.focus();

            }


            bigPlay.hidden = playing;


            bigPlay.setAttribute(

                "aria-label",

                video.ended

                    ? "Replay video"

                    : "Play video"

            );

        }


        /* ==========================================
           05. PLAY / PAUSE
           ========================================== */

        async function togglePlayback() {

            if (
                video.paused ||
                video.ended
            ) {

                try {

                    if (video.ended) {

                        video.currentTime = 0;

                    }

                    await video.play();

                } catch (error) {

                    showStatus(

                        "Unable to play this video. " +

                        "Please try again."

                    );

                }

            } else {

                video.pause();

            }

        }


        bigPlay.addEventListener(

            "click",

            togglePlayback

        );


        toggle.addEventListener(

            "click",

            togglePlayback

        );


        video.addEventListener(

            "click",

            () => {

                if (
                    player.classList.contains(
                        "is-enhanced"
                    )
                ) {

                    togglePlayback();

                }

            }

        );


        video.addEventListener(
            "play",
            syncPlayback
        );

        video.addEventListener(
            "playing",
            syncPlayback
        );

        video.addEventListener(
            "pause",
            syncPlayback
        );

        video.addEventListener(
            "ended",
            syncPlayback
        );


        /* ==========================================
           06. VOLUME CONTROL
           ========================================== */

        function syncVolume() {

            const muted = (

                video.muted ||

                video.volume === 0

            );

            player.classList.toggle(

                "is-muted",

                muted

            );

            mute.setAttribute(

                "aria-label",

                muted

                    ? "Unmute video"

                    : "Mute video"

            );

            mute.title = muted

                ? "Unmute"

                : "Mute";

        }


        mute.addEventListener("click", () => {

            if (
                video.muted ||
                video.volume === 0
            ) {

                if (video.volume === 0) {

                    video.volume = 1;

                }

                video.muted = false;

            } else {

                video.muted = true;

            }

            syncVolume();

        });


        video.addEventListener(

            "volumechange",

            syncVolume

        );


        /* ==========================================
           07. UPDATE PLAYBACK PROGRESS
           ========================================== */

        function syncProgress() {

            const duration = video.duration;

            const current = video.currentTime || 0;

            currentTime.textContent = formatTime(
                current
            );

            durationTime.textContent = formatTime(
                duration
            );

            const validDuration = (

                Number.isFinite(duration) &&

                duration > 0

            );

            progress.disabled = !validDuration;

            const percentage = validDuration

                ? Math.min(

                    100,

                    Math.max(

                        0,

                        (current / duration) * 100

                    )

                )

                : 0;


            progress.value = Math.round(

                percentage * 10

            );


            player.style.setProperty(

                "--player-progress",

                `${percentage}%`

            );


            progress.setAttribute(

                "aria-valuetext",

                `${formatTime(current)} of ` +

                `${formatTime(duration)}`

            );

        }


        progress.addEventListener("input", () => {

            if (

                !Number.isFinite(video.duration) ||

                video.duration <= 0

            ) return;


            const percentage = (

                Number(progress.value) / 1000

            );


            try {

                video.currentTime = (

                    percentage *

                    video.duration

                );

                syncProgress();

            } catch (error) {

                showStatus(

                    "Seeking is not available yet."

                );

            }

        });


        [

            "loadedmetadata",

            "durationchange",

            "timeupdate",

            "seeking",

            "seeked",

            "ended"

        ].forEach(event => {

            video.addEventListener(

                event,

                syncProgress

            );

        });


        /* ==========================================
           08. PLAYBACK SPEED
           ========================================== */

        const playbackSpeeds = [

            0.75,

            1,

            1.25,

            1.5,

            2

        ];


        function syncSpeed() {

            speed.textContent = (

                `${video.playbackRate}×`

            );

            speed.setAttribute(

                "aria-label",

                "Playback speed: " +

                `${video.playbackRate} times. ` +

                "Press to change speed."

            );

        }


        speed.addEventListener("click", () => {

            const currentIndex =

                playbackSpeeds.indexOf(

                    video.playbackRate

                );

            const nextIndex = (

                currentIndex + 1

            ) % playbackSpeeds.length;


            try {

                video.playbackRate =

                    playbackSpeeds[nextIndex];

                syncSpeed();

            } catch (error) {

                showStatus(

                    "This playback speed is unavailable."

                );

            }

        });


        video.addEventListener(

            "ratechange",

            syncSpeed

        );


        /* ==========================================
           09. FULLSCREEN SUPPORT
           ========================================== */

        const canFullscreen = Boolean(

            (

                document.fullscreenEnabled &&

                player.requestFullscreen

            )

            ||

            typeof video.webkitEnterFullscreen

                === "function"

        );


        fullscreen.hidden = !canFullscreen;


        function syncFullscreen() {

            const active = (

                document.fullscreenElement

                === player

            );


            fullscreen.setAttribute(

                "aria-label",

                active

                    ? "Exit fullscreen"

                    : "Enter fullscreen"

            );


            fullscreen.title = active

                ? "Exit fullscreen"

                : "Fullscreen";

        }


        fullscreen.addEventListener(

            "click",

            async () => {

                try {

                    if (

                        document.fullscreenElement

                        === player

                    ) {

                        await document.exitFullscreen();

                        return;

                    }


                    if (

                        document.fullscreenEnabled &&

                        player.requestFullscreen

                    ) {

                        await player.requestFullscreen();

                        return;

                    }


                    // Native fullscreen fallback
                    // for compatible mobile Safari versions.

                    if (

                        typeof video.webkitEnterFullscreen

                        === "function"

                    ) {

                        video.webkitEnterFullscreen();

                    }

                } catch (error) {

                    showStatus(

                        "Fullscreen is unavailable " +

                        "on this device."

                    );

                }

            }

        );


        document.addEventListener(

            "fullscreenchange",

            syncFullscreen

        );


        /* ==========================================
           10. BUFFERING AND PLAYBACK ERRORS
           ========================================== */

        video.addEventListener("waiting", () => {

            if (!video.paused) {

                showStatus("Loading video...");

            }

        });


        video.addEventListener("playing", () => {

            clearTimeout(statusTimer);

            status.hidden = true;

        });


        video.addEventListener("error", () => {

            syncPlayback();

            showStatus(

                "This video could not be loaded."

            );

        });


        /* ==========================================
           11. GALLERY INTERACTION PROTECTION

           Do not interpret video control gestures
           as photograph carousel swipes.
           ========================================== */

        player.addEventListener(

            "touchstart",

            event => {

                event.stopPropagation();

            },

            { passive: true }

        );


        /* ==========================================
           12. ACTIVATE CUSTOM PLAYER

           Native controls are retained until
           custom controls are ready.
           ========================================== */

        syncPlayback();

        syncVolume();

        syncProgress();

        syncSpeed();

        syncFullscreen();


        player.classList.add("is-enhanced");

        controls.hidden = false;

        brand.hidden = false;

        video.controls = false;

    }


    /* ==============================================
       13. INITIALISE ALL PROJECT VIDEOS
       ============================================== */

    function init() {

        document.querySelectorAll(

            "[data-video-player]"

        ).forEach(player => {

            try {

                initialisePlayer(player);

            } catch (error) {

                console.error(

                    "Jet & Rinse video player:",

                    error

                );

                // Restore browser controls if
                // custom initialisation fails.

                const video = player.querySelector(
                    "[data-video-element]"
                );

                const controls = player.querySelector(
                    "[data-video-controls]"
                );

                const bigPlay = player.querySelector(
                    "[data-video-big-play]"
                );

                const brand = player.querySelector(
                    "[data-video-brand]"
                );

                player.classList.remove(
                    "is-enhanced"
                );

                if (video) video.controls = true;

                if (controls) controls.hidden = true;

                if (bigPlay) bigPlay.hidden = true;

                if (brand) brand.hidden = true;

            }

        });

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