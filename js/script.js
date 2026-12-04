/* =========================================================
   DIVERGLOBOS · INTERACCIÓN Y ANIMACIONES
   Un solo archivo para todas las páginas: cada bloque
   comprueba si su sección existe antes de activarse.
   ========================================================= */

document.addEventListener("DOMContentLoaded", () => {

    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
    const supportsObserver = "IntersectionObserver" in window;


    // =================================
    // MENÚ PARA MÓVILES
    // =================================

    const menuToggle = document.getElementById("menu-toggle");
    const mainNav = document.getElementById("main-nav");

    if (menuToggle && mainNav) {
        const setMenu = (open) => {
            mainNav.classList.toggle("is-open", open);
            menuToggle.setAttribute("aria-expanded", String(open));
            menuToggle.setAttribute("aria-label", open ? "Cerrar menú" : "Abrir menú");
        };

        menuToggle.addEventListener("click", () => {
            setMenu(!mainNav.classList.contains("is-open"));
        });

        mainNav.querySelectorAll("a").forEach((link) => {
            link.addEventListener("click", () => setMenu(false));
        });

        document.addEventListener("keydown", (event) => {
            if (event.key === "Escape" && mainNav.classList.contains("is-open")) {
                setMenu(false);
                menuToggle.focus();
            }
        });

        document.addEventListener("click", (event) => {
            if (
                mainNav.classList.contains("is-open") &&
                !mainNav.contains(event.target) &&
                !menuToggle.contains(event.target)
            ) {
                setMenu(false);
            }
        });
    }


    // =================================
    // CABECERA: SOMBRA AL BAJAR
    // =================================

    const header = document.getElementById("site-header");

    if (header) {
        const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 16);

        onScroll();
        window.addEventListener("scroll", onScroll, { passive: true });
    }


    // =================================
    // PAUSAR ANIMACIONES FUERA DE PANTALLA
    // (globos, sello giratorio y formas)
    // =================================

    if (supportsObserver) {
        const pausable = document.querySelectorAll("[data-pause-offscreen]");

        const pauseObserver = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                entry.target.classList.toggle("is-paused", !entry.isIntersecting);
            });
        });

        pausable.forEach((element) => pauseObserver.observe(element));
    }


    // =================================
    // GLOBOS LIGADOS AL SCROLL
    // data-scroll="enter": los globos suben desde abajo al entrar la sección.
    // data-scroll="leave": el ramo de la portada se va volando al bajar.
    // =================================

    const scrollItems = Array.from(document.querySelectorAll("[data-scroll]"));
    const nativeScrollAnimations = window.CSS && CSS.supports("animation-timeline: view()");

    // Si el navegador anima con el scroll por sí solo (CSS), no hace falta script.
    if (scrollItems.length && !reduceMotion.matches && !nativeScrollAnimations) {
        const clamp = (value) => Math.max(0, Math.min(1, value));

        // Cada sección guarda qué mueve y cuánto, para no recalcularlo en cada frame.
        const items = scrollItems.map((element) => {
            const leave = element.dataset.scroll === "leave";
            const targets = leave
                ? Array.from(element.querySelectorAll(".bouquet"))
                : Array.from(element.querySelectorAll(".rising .balloon"));

            return {
                element,
                leave,
                targets: targets.map((node) => ({ node, travel: 0 })),
                target: 0,
                current: 0,
                visible: !supportsObserver
            };
        });

        function measure() {
            const vh = window.innerHeight;

            items.forEach((item) => {
                item.targets.forEach((entry) => {
                    entry.travel = item.leave
                        ? vh * 0.55
                        : parseFloat(getComputedStyle(entry.node).getPropertyValue("--travel")) || 0;
                });
            });
        }

        let frame = 0;

        function tick() {
            frame = 0;

            const vh = window.innerHeight;
            let moving = false;

            // 1) Leer todas las posiciones a la vez...
            items.forEach((item) => {
                if (!item.visible) {
                    return;
                }

                const rect = item.element.getBoundingClientRect();

                item.target = item.leave
                    ? clamp(-rect.top / (rect.height * 0.9))
                    : clamp((vh - rect.top) / (vh * 0.75 + rect.height * 0.35));
            });

            // 2) ...y después escribir solo transformaciones (sin recolocar la página).
            items.forEach((item) => {
                const gap = item.target - item.current;

                if (Math.abs(gap) < 0.0005) {
                    if (item.current === item.target) {
                        return;
                    }
                    item.current = item.target;
                } else {
                    item.current += gap * 0.2;
                    moving = true;
                }

                item.targets.forEach((entry) => {
                    entry.node.style.transform = `translate3d(0, ${(-item.current * entry.travel).toFixed(2)}px, 0)`;
                });
            });

            if (moving) {
                frame = requestAnimationFrame(tick);
            }
        }

        const requestTick = () => {
            if (!frame) {
                frame = requestAnimationFrame(tick);
            }
        };

        if (supportsObserver) {
            const scrollObserver = new IntersectionObserver((entries) => {
                entries.forEach((entry) => {
                    const item = items.find((candidate) => candidate.element === entry.target);
                    if (item) {
                        item.visible = entry.isIntersecting;
                    }
                });
                requestTick();
            }, { rootMargin: "20% 0px 20% 0px" });

            scrollItems.forEach((element) => scrollObserver.observe(element));
        }

        measure();
        window.addEventListener("scroll", requestTick, { passive: true });
        window.addEventListener("resize", () => {
            measure();
            requestTick();
        });
        requestTick();
    }


    // =================================
    // GLOBOS: EXPLOTAN AL HACER CLIC
    // =================================

    function popBalloon(balloon) {
        if (balloon.dataset.popped) {
            return;
        }

        balloon.dataset.popped = "true";

        const shape = balloon.querySelector("svg");
        const gentle = reduceMotion.matches;

        shape.animate(
            gentle
                ? [{ opacity: 1 }, { opacity: 0 }]
                : [
                    { opacity: 1, scale: "1" },
                    { opacity: 1, scale: "1.18", offset: 0.6 },
                    { opacity: 0, scale: "1.3" }
                ],
            { duration: gentle ? 200 : 140, easing: "ease-out", fill: "forwards" }
        );

        if (!gentle) {
            const pieces = 9;

            for (let index = 0; index < pieces; index++) {
                const bit = document.createElement("span");
                const angle = (index / pieces) * Math.PI * 2 + Math.random() * 0.4;
                const distance = 36 + Math.random() * 28;

                bit.className = "pop-bit";
                balloon.appendChild(bit);

                bit.animate(
                    [
                        { transform: "translate(0, 0) scale(1)", opacity: 1 },
                        {
                            transform: `translate(${Math.cos(angle) * distance}px, ${Math.sin(angle) * distance + 20}px) scale(0.3)`,
                            opacity: 0
                        }
                    ],
                    { duration: 520 + Math.random() * 220, easing: "cubic-bezier(0.16, 1, 0.3, 1)" }
                ).finished.then(() => bit.remove());
            }
        }

        // Se vuelve a inflar al rato
        window.setTimeout(() => {
            shape.animate(
                gentle
                    ? [{ opacity: 0 }, { opacity: 1 }]
                    : [
                        { opacity: 0, scale: "0.2" },
                        { opacity: 1, scale: "1.06", offset: 0.7 },
                        { opacity: 1, scale: "1" }
                    ],
                { duration: gentle ? 300 : 700, easing: "cubic-bezier(0.16, 1, 0.3, 1)", fill: "forwards" }
            ).finished.then(() => {
                shape.getAnimations().forEach((animation) => {
                    if (!(animation instanceof CSSAnimation)) {
                        animation.cancel();
                    }
                });

                delete balloon.dataset.popped;
            });
        }, 2200);
    }

    document.querySelectorAll(".bouquet .balloon, .rising .balloon").forEach((balloon) => {
        balloon.addEventListener("click", () => popBalloon(balloon));
    });


    // =================================
    // APARICIÓN AL HACER SCROLL
    // Todo es visible por defecto; solo se esconde lo que aún
    // está por debajo de la pantalla cuando el script funciona.
    // =================================

    const revealItems = Array.from(document.querySelectorAll("[data-reveal]"));
    const doodles = Array.from(document.querySelectorAll(".doodle[data-draw]"));

    if (supportsObserver && (revealItems.length || doodles.length)) {

        revealItems.forEach((item) => {
            if (item.dataset.reveal === "sticker" || item.dataset.reveal === "stagger") {
                const siblings = Array.from(item.parentElement.children);
                const position = Math.min(siblings.indexOf(item), 5);

                item.style.setProperty("--delay", `${position * 0.08}s`);
            }
        });

        const revealObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    const target = entry.target;

                    target.classList.remove("is-pending");
                    observer.unobserve(target);

                    // Quitar el retraso escalonado para que el hover responda al momento
                    window.setTimeout(() => target.style.removeProperty("--delay"), 1400);
                }
            });
        }, { rootMargin: "0px 0px -10% 0px", threshold: 0.1 });

        [...revealItems, ...doodles].forEach((item) => {
            const isDoodle = item.classList.contains("doodle");
            const belowFold = item.getBoundingClientRect().top > window.innerHeight * 0.92;

            // Los dibujos de la parte de arriba también se dibujan al cargar
            if (belowFold || isDoodle) {
                item.classList.add("is-pending");
                revealObserver.observe(item);
            }
        });

        document.documentElement.classList.add("has-reveal");
    }


    // =================================
    // VISOR DE FOTOS AMPLIADAS
    // Cualquier [data-gallery] con botones .photo-tile
    // =================================

    const lightbox = document.getElementById("lightbox");
    const lightboxImage = document.getElementById("lightbox-image");
    const lightboxCaption = document.getElementById("lightbox-caption");

    let activeTiles = [];
    let lightboxIndex = 0;
    let lightboxOrigin = null;
    let onLightboxClose = null;

    const canTransition = () =>
        typeof document.startViewTransition === "function" && !reduceMotion.matches;

    function showInLightbox(index) {
        lightboxIndex = (index + activeTiles.length) % activeTiles.length;

        const tile = activeTiles[lightboxIndex];
        const thumb = tile.querySelector("img");

        lightboxImage.src = tile.dataset.full || thumb.currentSrc || thumb.src;
        lightboxImage.alt = thumb.alt;
        lightboxCaption.textContent =
            `${tile.dataset.caption || thumb.alt} · ${lightboxIndex + 1} de ${activeTiles.length}`;
    }

    function openLightbox(tiles, index, closeCallback) {
        activeTiles = tiles;
        onLightboxClose = closeCallback || null;

        const thumb = tiles[index].querySelector("img");

        showInLightbox(index);
        lightboxOrigin = tiles[index];

        if (!canTransition()) {
            lightbox.classList.remove("has-vt");
            lightbox.showModal();
            return;
        }

        lightbox.classList.add("has-vt");
        thumb.style.viewTransitionName = "gallery-photo";

        document.startViewTransition(() => {
            thumb.style.viewTransitionName = "";
            lightboxImage.style.viewTransitionName = "gallery-photo";
            lightbox.showModal();
        }).finished.finally(() => {
            lightboxImage.style.viewTransitionName = "";
        });
    }

    function closeLightbox() {
        if (!lightbox.open) {
            return;
        }

        const tile = activeTiles[lightboxIndex];

        if (onLightboxClose) {
            onLightboxClose(lightboxIndex);
        }

        const thumb = tile.querySelector("img");
        const tileVisible = tile.offsetParent !== null;

        if (!canTransition() || !tileVisible) {
            lightbox.close();
            (tileVisible ? tile : lightboxOrigin).focus({ preventScroll: true });
            return;
        }

        lightboxImage.style.viewTransitionName = "gallery-photo";

        document.startViewTransition(() => {
            lightboxImage.style.viewTransitionName = "";
            thumb.style.viewTransitionName = "gallery-photo";
            lightbox.close();
        }).finished.finally(() => {
            thumb.style.viewTransitionName = "";
            tile.focus({ preventScroll: true });
        });
    }

    if (lightbox && lightboxImage) {
        document.getElementById("lightbox-close").addEventListener("click", closeLightbox);
        document.getElementById("lightbox-prev").addEventListener("click", () => showInLightbox(lightboxIndex - 1));
        document.getElementById("lightbox-next").addEventListener("click", () => showInLightbox(lightboxIndex + 1));

        lightbox.addEventListener("cancel", (event) => {
            event.preventDefault();
            closeLightbox();
        });

        lightbox.addEventListener("click", (event) => {
            if (event.target === lightbox) {
                closeLightbox();
            }
        });

        lightbox.addEventListener("keydown", (event) => {
            if (event.key === "ArrowLeft") {
                showInLightbox(lightboxIndex - 1);
            }

            if (event.key === "ArrowRight") {
                showInLightbox(lightboxIndex + 1);
            }
        });
    }


    // =================================
    // CARRUSEL (página de inicio)
    // =================================

    const viewport = document.getElementById("gallery-viewport");
    const track = document.getElementById("gallery-track");
    const previousButton = document.getElementById("gallery-prev");
    const nextButton = document.getElementById("gallery-next");
    const dotsContainer = document.getElementById("gallery-dots");

    if (viewport && track && previousButton && nextButton && dotsContainer) {
        const items = Array.from(track.querySelectorAll(".photo-tile"));

        let currentIndex = 0;
        let maxIndex = 0;
        let itemStep = 0;
        let visibleItems = 1;

        function measure() {
            const viewportWidth = viewport.clientWidth;
            const itemWidth = items[0].getBoundingClientRect().width;
            const gap = parseFloat(getComputedStyle(track).columnGap) || 0;

            itemStep = itemWidth + gap;
            visibleItems = Math.max(1, Math.floor((viewportWidth + gap) / itemStep + 0.05));
            maxIndex = Math.max(0, items.length - visibleItems);
            currentIndex = Math.min(currentIndex, maxIndex);

            buildDots();
            update();
        }

        function buildDots() {
            dotsContainer.innerHTML = "";

            for (let index = 0; index <= maxIndex; index++) {
                const dot = document.createElement("button");

                dot.type = "button";
                dot.className = "gallery-dot";
                dot.setAttribute("aria-label", `Ir a la foto ${index + 1}`);
                dot.addEventListener("click", () => goTo(index));
                dotsContainer.appendChild(dot);
            }
        }

        function update() {
            currentIndex = Math.max(0, Math.min(currentIndex, maxIndex));
            track.style.transform = `translateX(${-currentIndex * itemStep}px)`;

            previousButton.disabled = currentIndex === 0;
            nextButton.disabled = currentIndex >= maxIndex;

            items.forEach((item, index) => {
                const visible = index >= currentIndex && index < currentIndex + visibleItems;
                item.tabIndex = visible ? 0 : -1;
            });

            dotsContainer.querySelectorAll(".gallery-dot").forEach((dot, index) => {
                const active = index === currentIndex;

                dot.classList.toggle("active", active);
                active ? dot.setAttribute("aria-current", "true") : dot.removeAttribute("aria-current");
            });
        }

        function goTo(index) {
            currentIndex = Math.max(0, Math.min(index, maxIndex));
            update();
        }

        previousButton.addEventListener("click", () => goTo(currentIndex - 1));
        nextButton.addEventListener("click", () => goTo(currentIndex + 1));

        viewport.addEventListener("keydown", (event) => {
            if (event.key === "ArrowLeft") {
                event.preventDefault();
                goTo(currentIndex - 1);
            }

            if (event.key === "ArrowRight") {
                event.preventDefault();
                goTo(currentIndex + 1);
            }
        });

        // Arrastrar con el dedo o el ratón
        let startX = 0;
        let startY = 0;
        let distance = 0;
        let dragging = false;
        let locked = false;
        let suppressClick = false;

        viewport.addEventListener("pointerdown", (event) => {
            if (event.button !== 0) {
                return;
            }

            dragging = true;
            locked = false;
            suppressClick = false;
            distance = 0;
            startX = event.clientX;
            startY = event.clientY;
        });

        viewport.addEventListener("pointermove", (event) => {
            if (!dragging) {
                return;
            }

            const dx = event.clientX - startX;
            const dy = event.clientY - startY;

            if (!locked) {
                if (Math.abs(dx) < 6 && Math.abs(dy) < 6) {
                    return;
                }

                if (Math.abs(dy) > Math.abs(dx)) {
                    dragging = false;
                    return;
                }

                locked = true;
                track.classList.add("is-dragging");
                viewport.setPointerCapture(event.pointerId);
            }

            distance = dx;

            const atEdge = (currentIndex === 0 && dx > 0) || (currentIndex === maxIndex && dx < 0);

            track.style.transform =
                `translateX(${-currentIndex * itemStep + (atEdge ? dx * 0.3 : dx)}px)`;
        });

        function endDrag() {
            if (!dragging) {
                return;
            }

            dragging = false;
            track.classList.remove("is-dragging");

            if (!locked) {
                return;
            }

            suppressClick = Math.abs(distance) > 6;

            const threshold = Math.min(70, itemStep * 0.2);
            const steps = Math.max(1, Math.round(Math.abs(distance) / itemStep));

            if (distance < -threshold) {
                goTo(currentIndex + steps);
            } else if (distance > threshold) {
                goTo(currentIndex - steps);
            } else {
                update();
            }
        }

        viewport.addEventListener("pointerup", endDrag);
        viewport.addEventListener("pointercancel", endDrag);
        viewport.addEventListener("dragstart", (event) => event.preventDefault());

        // Al cerrar el visor, el carrusel se coloca en la foto vista
        const bringIntoView = (index) => {
            if (index < currentIndex || index >= currentIndex + visibleItems) {
                track.classList.add("is-dragging");
                goTo(Math.min(index, maxIndex));
                void track.offsetWidth;
                track.classList.remove("is-dragging");
            }
        };

        items.forEach((item, index) => {
            item.addEventListener("click", (event) => {
                if (suppressClick) {
                    event.preventDefault();
                    suppressClick = false;
                    return;
                }

                if (lightbox) {
                    openLightbox(items, index, bringIntoView);
                }
            });
        });

        let resizeTimer;

        window.addEventListener("resize", () => {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(measure, 100);
        });

        measure();
        window.addEventListener("load", measure);
    }


    // =================================
    // REJILLAS CON VISOR (creaciones, temáticas)
    // =================================

    document.querySelectorAll("[data-gallery='grid']").forEach((grid) => {
        const tiles = () => Array.from(grid.querySelectorAll(".photo-tile:not([hidden])"));

        grid.addEventListener("click", (event) => {
            const tile = event.target.closest(".photo-tile");

            if (!tile || !lightbox) {
                return;
            }

            const list = tiles();
            openLightbox(list, list.indexOf(tile));
        });
    });


    // =================================
    // FILTROS DE CREACIONES
    // =================================

    const filterButtons = Array.from(document.querySelectorAll(".filter"));
    const filterGrid = document.getElementById("photo-grid");

    if (filterButtons.length && filterGrid) {
        const tiles = Array.from(filterGrid.querySelectorAll(".photo-tile"));
        const status = document.getElementById("filter-status");

        // Número de fotos en cada filtro
        filterButtons.forEach((button) => {
            const value = button.dataset.filter;
            const total = value === "todas"
                ? tiles.length
                : tiles.filter((tile) => tile.dataset.category === value).length;

            const count = document.createElement("span");
            count.className = "count";
            count.textContent = total;
            button.appendChild(count);
        });

        function applyFilter(value) {
            filterButtons.forEach((button) => {
                button.setAttribute("aria-pressed", String(button.dataset.filter === value));
            });

            let shown = 0;

            tiles.forEach((tile) => {
                const match = value === "todas" || tile.dataset.category === value;
                tile.hidden = !match;
                shown += match ? 1 : 0;
            });

            if (status) {
                status.textContent = `Mostrando ${shown} ${shown === 1 ? "decoración" : "decoraciones"}`;
            }
        }

        filterButtons.forEach((button) => {
            button.addEventListener("click", () => {
                const value = button.dataset.filter;

                if (!canTransition()) {
                    applyFilter(value);
                    return;
                }

                // Cada foto se desliza a su nuevo sitio
                tiles.forEach((tile, index) => {
                    tile.style.viewTransitionName = `tile-${index}`;
                });

                document.startViewTransition(() => applyFilter(value)).finished.finally(() => {
                    tiles.forEach((tile) => {
                        tile.style.viewTransitionName = "";
                    });
                });
            });
        });
    }


    // =================================
    // VOLVER ARRIBA Y AÑO DEL PIE
    // =================================

    const toTop = document.getElementById("to-top");

    if (toTop) {
        toTop.addEventListener("click", () => {
            window.scrollTo({ top: 0, behavior: reduceMotion.matches ? "auto" : "smooth" });
        });
    }

    const yearElement = document.getElementById("current-year");

    if (yearElement) {
        yearElement.textContent = new Date().getFullYear();
    }

});
