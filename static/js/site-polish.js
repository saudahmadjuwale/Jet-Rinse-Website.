/* Jet & Rinse — Signature Motion V7.4
 * Lazy section preparation; compatible with existing motion.css V7.2 + V7.3 additions.
 * No audit detection, no changes to the approved motion timings.
 */
"use strict";
(() => {
    function init() {
        const root = document.documentElement, body = document.body;
        if (root.dataset.jrV7Initialised === "true") return;
        root.dataset.jrV7Initialised = "true";
        const header = document.querySelector("#site-header, .site-header");
        const home = body.classList.contains("homepage");
        const dedicated = body.matches(".jr-service-page, .jr-work-page, .jr-project-page");
        const legal = body.classList.contains("jr-legal-page");
        const reduced = matchMedia("(prefers-reduced-motion: reduce)");
        const desktop = matchMedia("(min-width: 901px)");
        const MOTION = {initialDelay:300, stagger:250, boxDuration:100, contentDuration:250, innerDelay:150, innerStagger:120, maxStagger:200, distance:10};
        const STORY = {lineDuration:350, pauseAfterStep:20, pauseAfterLine:0, finalPause:0};
        const EASING = "cubic-bezier(0.42, 0, 0.58, 1)";
        const PREPARE_MARGIN = 700;
        const sections = home ? [...document.querySelectorAll("section")].filter(s => !s.closest("header, footer, [data-jr-no-motion]") && !s.parentElement.closest("section")) : dedicated ? [...document.querySelectorAll("#main-content [data-jr-motion-section]")].filter(s => !s.closest("[data-jr-no-motion]") && !s.parentElement.closest("[data-jr-motion-section]")) : [];
        const hero = home ? sections.find(s => s.dataset.jrKind === "hero" || /hero/i.test(s.id + " " + s.className)) : null;
        const quote = document.getElementById("quote");
        const quotePanel = document.querySelector(".quote-form-panel");
        const whatsapp = document.querySelector(".floating-whatsapp") || [...document.querySelectorAll('a[href*="wa.me/"],a[href*="api.whatsapp.com/"]')].find(e => getComputedStyle(e).position === "fixed");
        let headerHeight = header ? Math.ceil(header.getBoundingClientRect().height) : 0;
        let frame = 0, headerDirty = false, activeTarget, lastOverlap;
        const navigation = [];
        if (header && home) {
            for (const link of header.querySelectorAll("nav a[href]")) {
                if (link.closest(".btn")) continue;
                try {
                    const url = new URL(link.href);
                    if (url.origin !== location.origin || url.pathname !== location.pathname) continue;
                    const target = url.hash ? document.getElementById(decodeURIComponent(url.hash.slice(1))) : !url.search ? hero : null;
                    if (target) navigation.push({link,target});
                } catch { /* Invalid anchor: retain native behaviour. */ }
            }
        }
        const targets = [...new Set(navigation.map(n => n.target))];
        root.style.setProperty("--jr-header-height", `${headerHeight}px`);
        if (whatsapp) whatsapp.dataset.jrWhatsapp = "";
        for (const {link} of navigation) {link.dataset.jrNav = ""; link.classList.add("jr-motion-nav");}
        let viewportMotionCheck = () => null;
        function updateViewport() {
            frame = 0;
            let changed = false;
            if (headerDirty) {
                headerDirty = false;
                const h = header ? Math.ceil(header.getBoundingClientRect().height) : 0;
                changed = h !== headerHeight; headerHeight = h;
            }
            const marker = headerHeight + Math.min(140, Math.max(35,(innerHeight-headerHeight)*.22));
            const positions = targets.map(target => ({target,top:target.getBoundingClientRect().top})).sort((a,b)=>a.top-b.top);
            let next = positions[0]?.target;
            for (const p of positions) if (p.top <= marker) next = p.target;
            if (quote && next !== undefined && quote.getBoundingClientRect().top <= marker) next = null;
            const rect = whatsapp && quotePanel ? quotePanel.getBoundingClientRect() : null;
            const overlap = !!(rect && rect.bottom > innerHeight-100 && rect.top < innerHeight && rect.right > innerWidth-100);
            const action = viewportMotionCheck();
            if (changed) root.style.setProperty("--jr-header-height",`${headerHeight}px`);
            if (next !== undefined && next !== activeTarget) {
                activeTarget = next;
                for (const {link,target} of navigation) {
                    const active = target === next;
                    link.classList.toggle("active",active); link.classList.toggle("is-active",active);
                    if (active) link.setAttribute("aria-current",target===hero?"page":"location"); else link.removeAttribute("aria-current");
                }
            }
            if (whatsapp && overlap !== lastOverlap) {
                lastOverlap = overlap;
                whatsapp.classList.toggle("jr-wa-docked",overlap); whatsapp.classList.toggle("jr-wa-over-form",overlap);
            }
            if (action) action();
        }
        function scheduleUpdate() {if (!frame) frame=requestAnimationFrame(updateViewport);}
        function measureHeader() {headerDirty=true; scheduleUpdate();}
        if (header && "ResizeObserver" in window) new ResizeObserver(measureHeader).observe(header);
        addEventListener("resize",measureHeader,{passive:true}); addEventListener("scroll",scheduleUpdate,{passive:true}); addEventListener("hashchange",scheduleUpdate);
        scheduleUpdate();
        if (home || dedicated || legal) document.addEventListener("click",event=>{
            if(event.defaultPrevented || event.button!==0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
            const link=event.target.closest("a[href]");
            if(!link || link.hasAttribute("download") || (link.target && link.target!=="_self")) return;
            try {
                const url=new URL(link.href);
                if(url.origin!==location.origin || url.pathname!==location.pathname || url.search!==location.search || !url.hash) return;
                const target=document.getElementById(decodeURIComponent(url.hash.slice(1))); if(!target) return;
                event.preventDefault();
                const top=Math.max(0,target.getBoundingClientRect().top+scrollY-headerHeight-12);
                if(location.hash!==url.hash) history.pushState(null,"",url.hash);
                scrollTo({top,behavior:reduced.matches?"instant":"smooth"});
            } catch { /* Retain native navigation for invalid URLs. */ }
        });
        if (!(home||dedicated) || legal || reduced.matches || !sections.length || !("IntersectionObserver" in window) || !("animate" in Element.prototype)) return;
        const BOX = [".service-card", ".work-card", ".portfolio-card", ".work-card-image", ".work-card-footer", ".work-empty-state", ".review-card", ".reviews-card", ".review-placeholder", ".process-card", ".process-icon", ".area-card", ".coverage-card", ".area-row", ".area-item", ".feature-card", ".trust-card", ".benefit-card", ".jr-faq-contact", ".jr-faq-item", ".quote-form-panel", ".quote-contact", ".quote-review", "[data-jr-box]", "article", ...(dedicated?[".jr-service-frame", ".jr-service-highlight", ".jr-service-feature", ".jr-service-feature-icon", ".jr-service-step", ".jr-inner-contact", ".jr-inner-contact-icon", ".jr-inner-final-cta", ".jr-work-hero-panel", ".jr-work-filter-panel", ".jr-work-empty", ".jr-project-detail-media", ".jr-project-info-card", ".jr-project-contact-card", ".jr-project-contact-icon", ".jr-project-explore"]:[])].join(",");
        const ATOMIC = ["h1","h2","h3","h4","h5","h6","p","a","button","label","summary","small","svg","blockquote","address","input:not([type='hidden'])","textarea","select",".eyebrow",".hero-eyebrow",".hero-badge",".section-eyebrow",".section-kicker",".process-number",".process-action-note",".work-service-label",".work-card-meta",".work-media-type",".work-card-link",".work-demo-notice",".work-empty-icon",".work-filter",".work-results",".service-card-badge",".service-card-category",".area-icon",".jr-faq-eyebrow",".jr-faq-contact-icon",".jr-faq-contact-label",".quote-field",".quote-wizard-header",".quote-service-fieldset",".quote-upload-field",".quote-privacy",".quote-step-reassurance",".quote-error-summary","[data-jr-content]", ...(dedicated?[".jr-inner-breadcrumb",".jr-inner-kicker",".jr-inner-number",".jr-inner-coverage",".jr-service-image-label",".jr-step-number",".jr-work-panel-label",".jr-work-panel-divider",".jr-work-panel-location",".jr-work-project-count",".jr-work-filter-heading",".jr-work-empty-icon",".jr-project-small-label",".jr-project-media-count",".jr-project-status",".jr-project-fact",".jr-project-category",".jr-project-gallery-note"]:[])].join(",");
        const PROTECTED = "header,footer,script,style,noscript,template,[hidden],[data-jr-no-motion],[data-jr-whatsapp],.quote-honeypot,input[type='hidden']"+(dedicated?",.jr-work-panel-overlay":"");
        const MEDIA="img,video,picture,[data-project-gallery]";
        const NESTED=[BOX,ATOMIC,MEDIA].join(",");
        const records=new Map(), prepared=new Set(), roots=new Set(), animations=new Map(), storyRecords=new Set();
        const critical=new Set(), ancestors=new Set();
        if(hero) for(const e of hero.querySelectorAll("h1,img,picture")) {critical.add(e); for(let p=e.parentElement;p && p!==hero;p=p.parentElement) ancestors.add(p);}
        let enabled=true, preparationObserver, elementObserver, processObserver, storyTrack=null, storyStarted=false, storyFinished=false, processCards=[], processEnding=[];
        const wait=ms=>ms>0?new Promise(resolve=>setTimeout(resolve,ms)):Promise.resolve();
        const margin=()=>`-${Math.min(headerHeight,Math.max(0,innerHeight-1))}px 0px 0px 0px`;
        function collect(container,section,parent,batch) {
            for(const e of container.children) {
                if(e.matches(PROTECTED)||critical.has(e)) continue;
                if(ancestors.has(e)) {collect(e,section,parent,batch);continue;}
                const style=getComputedStyle(e);
                if(style.display==="none"||style.visibility==="hidden"||style.visibility==="collapse") continue;
                let type=e.matches("[data-project-gallery]")?"media":e.matches(BOX)?"box":e.matches(MEDIA)?"media":e.matches(ATOMIC)?"content":null;
                if(!type && [...e.childNodes].some(n=>n.nodeType===Node.TEXT_NODE && n.textContent.trim()) && !e.querySelector(NESTED)) type="content";
                if(!type){collect(e,section,parent,batch);continue;}
                const rect=e.getBoundingClientRect(); if(!rect.width||!rect.height) continue;
                const r={element:e,section,parent,children:[],state:"pending",promise:null,bottom:rect.bottom};
                r.type=type; batch.push(r); records.set(e,r);
                if(parent) parent.children.push(r); else roots.add(r);
                if(type==="box") collect(e,section,r,batch);
            }
        }
        function finish(r){r.state="complete";r.element.classList.remove("jr-v7-pending","jr-v7-running");r.element.dataset.jrMotion="complete"; const a=animations.get(r.element);if(a){animations.delete(r.element);a.cancel();} elementObserver?.unobserve(r.element);}
        function reveal(r){finish(r);r.children.forEach(reveal);if(r.element.matches(".process-card"))r.element.dataset.jrStoryComplete="true";}
        async function play(r){
            if(r.promise)return r.promise;if(r.state==="complete")return;
            r.promise=(async()=>{
                const e=r.element;
                if(!enabled||reduced.matches||!e.isConnected||e.closest("[hidden]")||!e.classList.contains("jr-v7-pending")){reveal(r);return;}
                const frames=r.type==="media"?[{opacity:0},{opacity:1}]:[{opacity:0,translate:`0 ${MOTION.distance}px`},{opacity:1,translate:"0 0"}];
                r.state="running";e.dataset.jrMotion="running";e.classList.add("jr-v7-running");
                try{const a=e.animate(frames,{duration:r.type==="box"?MOTION.boxDuration:MOTION.contentDuration,easing:EASING,fill:"both"});animations.set(e,a);e.classList.remove("jr-v7-pending");await a.finished;}catch{reveal(r);return;}
                if(r.state==="complete")return;finish(r);
                if(r.children.length){await wait(MOTION.innerDelay);await Promise.all(r.children.map(async(c,i)=>{await wait(Math.min(i*MOTION.innerStagger,MOTION.maxStagger));await play(c);}));}
                if(e.matches(".process-card"))e.dataset.jrStoryComplete="true";
            })();return r.promise;
        }
        function setLine(p){storyTrack?.style.setProperty("--jr-line-hidden",`${100-p}%`);}
        function finishStory(){storyFinished=true;processObserver?.disconnect();processCards.forEach(reveal);processEnding.forEach(reveal);if(storyTrack){storyTrack.classList.remove("jr-story-track");storyTrack.style.removeProperty("--jr-line-hidden");storyTrack.style.removeProperty("--jr-line-duration");}}
        function storyStop(){return !enabled||storyFinished||reduced.matches||!desktop.matches;}
        async function playStory(){if(storyStarted||storyFinished)return;storyStarted=true;try{await wait(MOTION.initialDelay);for(let i=0;i<processCards.length;i++){if(storyStop())return finishStory();await play(processCards[i]);await wait(STORY.pauseAfterStep);if(storyStop())return finishStory();if(i<processCards.length-1){setLine((i+1)/(processCards.length-1)*100);await wait(STORY.lineDuration);await wait(STORY.pauseAfterLine);}}await wait(STORY.finalPause);if(storyStop())return finishStory();await Promise.all(processEnding.map(async(r,i)=>{await wait(i*MOTION.stagger);await play(r);}));setLine(100);storyFinished=true;}catch(error){console.error("Process animation",error);finishStory();}}
        function stop(){enabled=false;preparationObserver?.disconnect();elementObserver?.disconnect();processObserver?.disconnect();roots.forEach(reveal);finishStory();root.classList.remove("jr-motion-ready");}
        function prepare(section,initial=false){
            if(!enabled||prepared.has(section))return;
            prepared.add(section);preparationObserver?.unobserve(section);
            // Never hide a section that a fast scroll or deep link has already exposed.
            const bounds=section.getBoundingClientRect();
            if(!initial && bounds.top<innerHeight && bounds.bottom>headerHeight)return;
            if(bounds.bottom<=headerHeight)return;
            const batch=[];collect(section,section,null,batch);
            const grid=home&&section.id==="how-it-works"?section.querySelector(".process-grid"):null;
            const cards=grid&&desktop.matches?[...grid.querySelectorAll(":scope > .process-card")].map(e=>records.get(e)).filter(Boolean):[];
            const gridBottom=grid?.getBoundingClientRect().bottom;
            // All geometry reads above; only writes below.
            for(const r of batch){const e=r.element;e.classList.remove("jr-v6-pending","jr-v6-content","jr-v6-container","jr-v6-media");e.classList.add("jr-v7-pending");e.dataset.jrMotion="pending";}
            if(cards.length===4){storyTrack=grid;processCards=cards;processEnding=batch.filter(r=>!r.parent&&r.element.closest(".process-action"));[...cards,...processEnding].forEach(r=>storyRecords.add(r));grid.classList.add("jr-story-track");grid.style.setProperty("--jr-line-duration",`${STORY.lineDuration}ms`);setLine(0);if(gridBottom<=headerHeight)finishStory();else{processObserver=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){processObserver.disconnect();playStory();}},{threshold:0,rootMargin:margin()});processObserver.observe(grid);}}
            for(const r of batch){if(r.parent||storyRecords.has(r))continue;if(r.bottom<=headerHeight)reveal(r);else elementObserver.observe(r.element);}
        }
        try{
            elementObserver=new IntersectionObserver(entries=>{
                if(!enabled)return;
                const visible=[],skipped=[];
                for(const entry of entries){const r=records.get(entry.target);if(!r||r.state!=="pending")continue;if(entry.isIntersecting)visible.push(r);else if(entry.boundingClientRect.bottom<=headerHeight)skipped.push(r);}
                skipped.forEach(reveal);
                visible.sort((a,b)=>a.element===b.element?0:a.element.compareDocumentPosition(b.element)&Node.DOCUMENT_POSITION_FOLLOWING?-1:1);
                const counts=new Map();for(const r of visible){elementObserver.unobserve(r.element);r.state="scheduled";const i=counts.get(r.section)||0;counts.set(r.section,i+1);setTimeout(()=>play(r).catch(()=>reveal(r)),MOTION.initialDelay+Math.min(i*MOTION.stagger,MOTION.maxStagger));}
            },{threshold:0,rootMargin:margin()});
            // Prepare only the initial viewport synchronously. Later sections are prepared ahead of scroll.
            const initial=sections.filter(s=>{const r=s.getBoundingClientRect();return r.top<innerHeight&&r.bottom>headerHeight;});
            root.style.setProperty("--jr-line-duration",`${STORY.lineDuration}ms`);
            // Prepare initial visible sections before enabling the pending CSS state.
            initial.forEach(s=>prepare(s,true));
            root.classList.add("jr-motion-ready");
            preparationObserver=new IntersectionObserver(entries=>{
                if(!enabled)return;
                try{for(const entry of entries)if(entry.isIntersecting)prepare(entry.target);}catch(error){console.error("Motion preparation",error);stop();}
            },{threshold:0,rootMargin:`0px 0px ${PREPARE_MARGIN}px 0px`});
            for(const s of sections)if(!prepared.has(s))preparationObserver.observe(s);
        }catch(error){console.error("Jet & Rinse motion",error);stop();}
        viewportMotionCheck=()=>enabled&&storyTrack&&!storyFinished&&storyTrack.getBoundingClientRect().bottom<=headerHeight?finishStory:null;
        desktop.addEventListener?.("change",()=>{if(storyTrack&&!desktop.matches)finishStory();});
        let scrollTimer;
        addEventListener("scroll",()=>{if(!enabled)return;clearTimeout(scrollTimer);scrollTimer=setTimeout(()=>{if(!enabled)return;const skipped=[...roots].filter(r=>!storyRecords.has(r)&&r.state!=="complete"&&r.element.isConnected&&r.element.getBoundingClientRect().bottom<=headerHeight);skipped.forEach(reveal);},150);},{passive:true});
        const form=document.getElementById("quote-form");
        if(form){const revealQuote=()=>{const section=sections.find(s=>s.contains(form));if(section){prepared.add(section);preparationObserver?.unobserve(section);}for(const r of roots)if(r.element.closest(".quote-section"))reveal(r);};form.addEventListener("focusin",revealQuote,{once:true});form.addEventListener("pointerdown",revealQuote,{once:true});if(form.querySelector(".quote-field-error,.quote-error-summary:not([hidden])"))revealQuote();}
        document.addEventListener("jr:projects-updated",()=>{for(const r of roots)if(!r.element.isConnected)reveal(r);scheduleUpdate();});
        reduced.addEventListener?.("change",e=>{if(e.matches)stop();});
        document.addEventListener("keydown",e=>{if(e.key==="Tab")stop();});
        addEventListener("beforeprint",stop);addEventListener("pageshow",e=>{if(e.persisted){stop();measureHeader();}});
    }
    if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})();
