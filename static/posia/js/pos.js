(() => {
    "use strict";

    const catalogNode = document.getElementById("pos-catalogo");
    if (!catalogNode) {
        return;
    }

    const catalog = JSON.parse(catalogNode.textContent);
    const byId = new Map(catalog.map((product) => [String(product.id), product]));
    const initialNode = document.getElementById("pos-initial-items");
    const initial = (() => {
        try {
            const parsed = JSON.parse(initialNode ? initialNode.textContent : "[]");
            return Array.isArray(parsed) ? parsed : [];
        } catch (error) {
            return [];
        }
    })();

    const saleNode = document.getElementById("pos-sale-id");
    const saleComplete = Boolean(
        saleNode &&
            saleNode.textContent.trim() &&
            saleNode.textContent.trim() !== "null"
    );

    const storageKey = "posia.cart.v1";
    const columnsKey = "posia.columns.v1";

    const search = document.getElementById("busqueda");
    const searchForm = document.getElementById("search-form");
    const badges = document.getElementById("badges");
    const searchClear = document.getElementById("search-clear");
    const resultados = document.getElementById("resultados");
    const catalogCount = document.getElementById("catalog-count");
    const catTabs = Array.from(document.querySelectorAll(".cat-tab"));
    const columnButtons = Array.from(
        document.querySelectorAll(".segmented-btn")
    );
    let productGrid = resultados
        ? resultados.querySelector("#product-grid")
        : null;
    let catalogEmpty = resultados
        ? resultados.querySelector("#catalog-empty")
        : null;
    let cards = resultados
        ? Array.from(resultados.querySelectorAll(".product-card"))
        : [];

    const cartItems = document.getElementById("cart-items");
    const cartEmpty = document.getElementById("cart-empty");
    const cartCount = document.getElementById("cart-count");
    const cartTotal = document.getElementById("cart-total");
    const cartTotalMeta = document.getElementById("cart-total-meta");
    const cartClear = document.getElementById("cart-clear");
    const itemsInput = document.getElementById("items-input");
    const form = document.getElementById("form-pago");
    const payBtn = document.getElementById("pay-btn");
    const saleSuccess = document.getElementById("sale-success");
    const cartLive = document.getElementById("cart-live");
    const newSale = document.getElementById("new-sale");
    const lineTemplate = document.getElementById("cart-line-template");
    const cartRail = document.getElementById("carrito");
    const mobileCartBar = document.getElementById("mobile-cart-bar");
    const mobileCartCount = document.getElementById("mobile-cart-count");
    const mobileCartTotal = document.getElementById("mobile-cart-total");
    const compactMedia = window.matchMedia("(max-width: 980px)");

    const state = {
        items: new Map(),
    };

    const leerJsonScript = (id, valorPorDefecto) => {
        const node = document.getElementById(id);
        if (!node) {
            return valorPorDefecto;
        }
        try {
            return JSON.parse(node.textContent);
        } catch (error) {
            return valorPorDefecto;
        }
    };

    const busquedasIniciales = leerJsonScript("pos-busquedas", []);
    const categoriaInicial = leerJsonScript(
        "pos-categoria-activa",
        "todos"
    );

    let confirmadas = Array.isArray(busquedasIniciales)
        ? busquedasIniciales
              .map((busqueda) => String(busqueda || "").trim())
              .filter(Boolean)
        : [];
    let activeCategory =
        typeof categoriaInicial === "string" && categoriaInicial
            ? categoriaInicial
            : "todos";
    let searchProgramada = null;
    let ultimaPeticion = 0;
    let columns = "3";
    let canPay = false;
    let cartInView = false;
    let toastElement = null;
    let toastTimer = null;

    const normalize = (value) =>
        String(value || "")
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .toLowerCase()
            .trim();

    const searchUrl = (() => {
        if (searchForm) {
            const action = searchForm.getAttribute("action");
            if (action) {
                try {
                    return new URL(action, window.location.href).pathname;
                } catch (error) {
                    /* Usa la ruta actual como respaldo. */
                }
            }
        }
        return window.location.pathname;
    })();

    const ars = new Intl.NumberFormat("es-AR", {
        maximumFractionDigits: 0,
    });

    const money = (cents) => {
        const absolute = Math.abs(Math.round(cents));
        const units = Math.floor(absolute / 100);
        const remainder = absolute % 100;
        const sign = cents < 0 ? "-" : "";
        return `${sign}$ ${ars.format(units)}${
            remainder ? `,${String(remainder).padStart(2, "0")}` : ""
        }`;
    };

    const unitPrice = (product) =>
        Math.round(Number(product.precio) * 100);

    const totalCents = () => {
        let total = 0;
        state.items.forEach((quantity, id) => {
            const product = byId.get(id);
            if (product) {
                total += unitPrice(product) * quantity;
            }
        });
        return total;
    };

    const unitCount = () => {
        let total = 0;
        state.items.forEach((quantity) => {
            total += quantity;
        });
        return total;
    };

    const itemsPayload = () =>
        Array.from(state.items.entries()).map(([id, quantity]) => ({
            producto_id: Number(id),
            cantidad: quantity,
        }));

    const updateMobileBar = () => {
        if (!mobileCartBar) {
            return;
        }
        const successVisible = Boolean(
            saleSuccess && !saleSuccess.hidden
        );
        mobileCartBar.hidden = !(
            compactMedia.matches &&
            state.items.size > 0 &&
            !cartInView &&
            !successVisible
        );
    };

    const dismissToast = () => {
        if (toastTimer) {
            window.clearTimeout(toastTimer);
            toastTimer = null;
        }
        if (toastElement) {
            toastElement.remove();
            toastElement = null;
        }
    };

    const showToast = (message, action) => {
        dismissToast();
        const toast = document.createElement("div");
        toast.className = "toast";
        toast.setAttribute("role", "status");
        const text = document.createElement("span");
        text.textContent = message;
        toast.append(text);
        if (action) {
            const button = document.createElement("button");
            button.type = "button";
            button.textContent = action.label;
            button.addEventListener("click", () => {
                action.run();
                dismissToast();
            });
            toast.append(button);
        }
        document.body.append(toast);
        toastElement = toast;
        window.requestAnimationFrame(() => {
            toast.classList.add("is-visible");
        });
        toastTimer = window.setTimeout(() => {
            toast.classList.remove("is-visible");
            window.setTimeout(() => {
                toast.remove();
                if (toastElement === toast) {
                    toastElement = null;
                }
            }, 200);
        }, action ? 6000 : 3200);
    };

    const persist = () => {
        try {
            window.sessionStorage.setItem(
                storageKey,
                JSON.stringify({
                    items: Array.from(state.items.entries()).map(
                        ([id, quantity]) => ({
                            id: Number(id),
                            qty: quantity,
                        })
                    ),
                    savedAt: Date.now(),
                })
            );
        } catch (error) {
            /* El carrito sigue funcionando sin almacenamiento. */
        }
    };

    const clearPersisted = () => {
        try {
            window.sessionStorage.removeItem(storageKey);
        } catch (error) {
            /* Sin almacenamiento no hay nada que borrar. */
        }
    };

    const readPersisted = () => {
        try {
            const raw = window.sessionStorage.getItem(storageKey);
            if (!raw) {
                return null;
            }
            const parsed = JSON.parse(raw);
            return Array.isArray(parsed.items) ? parsed.items : null;
        } catch (error) {
            return null;
        }
    };

    const hydrate = () => {
        if (saleComplete) {
            clearPersisted();
            return;
        }
        const stored = readPersisted();
        const source = initial.length ? initial : stored || [];
        source.forEach((item) => {
            const id = String(item.producto_id ?? item.id ?? "");
            const quantity = Number(item.cantidad ?? item.qty ?? 0);
            const product = byId.get(id);
            if (!product || !Number.isFinite(quantity) || quantity < 1) {
                return;
            }
            const stock = Number(product.stock);
            const limit = stock > 0 ? stock : 99;
            state.items.set(id, Math.min(quantity, limit));
        });
        persist();
    };

    const updateCards = () => {
        cards.forEach((card) => {
            const id = String(card.dataset.productId);
            const quantity = state.items.get(id) || 0;
            const add = card.querySelector("[data-add]");
            const stepper = card.querySelector("[data-stepper]");
            const quantityLabel = stepper
                ? stepper.querySelector(".step-qty")
                : null;

            if (add) {
                add.hidden = quantity > 0;
            }
            if (stepper) {
                stepper.hidden = quantity === 0;
                const plus = stepper.querySelector('[data-step="1"]');
                const minus = stepper.querySelector('[data-step="-1"]');
                const stock = Number(card.dataset.stock);
                if (plus) {
                    plus.disabled = stock > 0 && quantity >= stock;
                }
                if (minus) {
                    minus.disabled = quantity <= 0;
                }
            }
            if (quantityLabel) {
                quantityLabel.textContent = String(quantity);
            }
            card.classList.toggle("is-in-cart", quantity > 0);
        });
    };

    const buildLine = (product, quantity, isNew) => {
        const fragment = lineTemplate.content.cloneNode(true);
        const line = fragment.querySelector(".cart-line");
        const id = String(product.id);
        const category = product.categoria_slug || "otros";
        const price = unitPrice(product);

        line.dataset.productoId = id;
        line.dataset.cantidad = String(quantity);

        const thumb = line.querySelector(".cart-thumb");
        thumb.dataset.cat = category;
        thumb
            .querySelector("use")
            .setAttribute("href", `#cat-${category}`);

        line.querySelector(".cart-line-name").textContent = product.nombre;

        const remove = line.querySelector(".cart-remove");
        remove.dataset.remove = id;
        remove.setAttribute(
            "aria-label",
            `Quitar ${product.nombre} del carrito`
        );

        line.querySelector(
            ".cart-line-unit"
        ).textContent = `${money(price)} c/u`;

        const quantityLabel = line.querySelector(".step-qty");
        quantityLabel.textContent = String(quantity);
        quantityLabel.dataset.qty = id;

        const stock = Number(product.stock);
        const stepButtons = line.querySelectorAll(".step-btn");
        stepButtons.forEach((button) => {
            const delta = button.dataset.step;
            button.dataset.id = id;
            button.setAttribute(
                "aria-label",
                delta === "-1"
                    ? `Quitar una unidad de ${product.nombre}`
                    : `Agregar una unidad de ${product.nombre}`
            );
            if (delta === "1") {
                button.disabled = stock > 0 && quantity >= stock;
            }
        });

        line.querySelector(".cart-line-total").textContent = money(
            price * quantity
        );

        if (isNew) {
            line.classList.add("is-new");
        }

        return line;
    };

    const refreshPaymentState = () => {
        canPay = state.items.size > 0;
        payBtn.disabled = !canPay;
    };

    const focusAfterRender = (focus) => {
        if (!focus) {
            return;
        }
        if (focus.type === "search") {
            search.focus();
            return;
        }
        if (focus.type === "card") {
            const card = productGrid.querySelector(
                `[data-product-id="${focus.id}"]`
            );
            const target = state.items.has(String(focus.id))
                ? card && card.querySelector('[data-stepper] [data-step="1"]')
                : card && card.querySelector("[data-add]");
            if (target && !target.disabled) {
                target.focus();
            } else {
                search.focus();
            }
            return;
        }
        if (focus.type === "cart-step") {
            const button = cartItems.querySelector(
                `.step-btn[data-id="${focus.id}"][data-step="${focus.step}"]`
            );
            if (button && !button.disabled) {
                button.focus();
            } else {
                search.focus();
            }
        }
    };

    const renderCart = (options = {}) => {
        const justAdded = options.justAdded || null;
        cartItems.replaceChildren();

        state.items.forEach((quantity, id) => {
            const product = byId.get(id);
            if (product) {
                cartItems.append(
                    buildLine(product, quantity, justAdded === id)
                );
            }
        });

        cartEmpty.hidden = state.items.size > 0;
        cartClear.disabled = state.items.size === 0;

        const count = unitCount();
        const total = totalCents();
        cartCount.textContent = String(count);
        if (cartTotalMeta) {
            cartTotalMeta.textContent = `${count} artículo${
                count === 1 ? "" : "s"
            }`;
        }
        cartTotal.textContent = money(total);
        if (mobileCartCount) {
            mobileCartCount.textContent = String(count);
        }
        if (mobileCartTotal) {
            mobileCartTotal.textContent = money(total);
        }
        itemsInput.value = JSON.stringify(itemsPayload());

        updateCards();
        refreshPaymentState();
        persist();
        updateMobileBar();

        focusAfterRender(options.focus);
    };

    const changeQuantity = (id, delta, options = {}) => {
        const key = String(id);
        const product = byId.get(key);
        if (!product) {
            return;
        }
        const current = state.items.get(key) || 0;
        const stock = Number(product.stock);
        const next = current + delta;

        if (delta > 0 && stock > 0 && next > stock) {
            showToast(`No hay más stock de ${product.nombre}.`);
            return;
        }

        if (next <= 0) {
            state.items.delete(key);
        } else {
            const limit = stock > 0 ? stock : 99;
            state.items.set(key, Math.min(next, limit));
        }

        renderCart({
            justAdded: delta > 0 ? key : null,
            focus: options.focus || null,
        });
    };

    const addProduct = (id, options = {}) => {
        const key = String(id);
        const product = byId.get(key);
        if (!product) {
            return false;
        }
        const current = state.items.get(key) || 0;
        const stock = Number(product.stock);
        if (stock > 0 && current >= stock) {
            showToast(`No hay más stock de ${product.nombre}.`);
            return false;
        }

        dismissSuccess();
        state.items.set(key, current + 1);

        renderCart({
            justAdded: key,
            focus: options.focus || null,
        });

        if (options.announce) {
            showToast(`${product.nombre} agregado al carrito.`);
        }
        return true;
    };

    const removeProduct = (id) => {
        state.items.delete(String(id));
        renderCart({ focus: { type: "search" } });
    };

    const clearCart = (announce = true) => {
        if (state.items.size === 0) {
            return;
        }
        const snapshot = new Map(state.items);
        state.items.clear();
        renderCart({ focus: { type: "search" } });
        if (announce) {
            showToast("Carrito vaciado.", {
                label: "Deshacer",
                run: () => {
                    snapshot.forEach((quantity, id) => {
                        state.items.set(id, quantity);
                    });
                    renderCart({ focus: { type: "search" } });
                },
            });
        }
    };

    const updateSearchClear = () => {
        if (searchClear) {
            searchClear.hidden = !search.value;
        }
    };

    const drawBadges = () => {
        if (!badges) {
            return;
        }
        badges.replaceChildren();
        const recientes = [...confirmadas].reverse();
        recientes.slice(0, 3).forEach((busqueda) => {
            const badge = document.createElement("li");
            badge.className = "search-badge";
            badge.textContent = busqueda;
            badges.append(badge);
        });
        if (recientes.length > 3) {
            const contador = document.createElement("li");
            contador.className = "search-badge search-badge--count";
            contador.textContent = `+${recientes.length - 3}`;
            badges.append(contador);
        }
    };

    const isSearchActive = () =>
        confirmadas.length > 0 || search.value.trim() !== "";

    const buildSearchUrl = (texto, page) => {
        const parametros = new URLSearchParams();
        const terminos =
            texto && confirmadas[confirmadas.length - 1] !== texto
                ? confirmadas.concat(texto)
                : confirmadas.slice();
        terminos.forEach((termino) => parametros.append("q", termino));
        if (
            terminos.length > 0 &&
            activeCategory &&
            activeCategory !== "todos"
        ) {
            parametros.append("cat", activeCategory);
        }
        if (page && String(page) !== "1") {
            parametros.append("page", String(page));
        }
        const query = parametros.toString();
        return query ? `${searchUrl}?${query}` : searchUrl;
    };

    const refreshResultRefs = () => {
        if (!resultados) {
            return;
        }
        productGrid = resultados.querySelector("#product-grid");
        catalogEmpty = resultados.querySelector("#catalog-empty");
        cards = Array.from(resultados.querySelectorAll(".product-card"));
        applyColumns();
    };

    const searchFetch = async (texto, options = {}) => {
        const peticion = ++ultimaPeticion;
        const url = buildSearchUrl(texto, options.page);
        try {
            const respuesta = await fetch(url, {
                credentials: "same-origin",
                headers: { "X-Requested-With": "XMLHttpRequest" },
            });
            if (!respuesta.ok) {
                throw new Error("No se pudo buscar.");
            }
            const html = await respuesta.text();
            // Solo aplica la respuesta más reciente: evita swaps desordenados.
            if (peticion !== ultimaPeticion) {
                return;
            }
            const pagina = new DOMParser().parseFromString(
                html,
                "text/html"
            );
            const nuevosResultados = pagina.getElementById("resultados");
            if (!nuevosResultados || !resultados) {
                return;
            }
            const nuevaCuenta = pagina.getElementById("catalog-count");
            const cuentaTexto = nuevaCuenta
                ? nuevaCuenta.textContent.trim()
                : "";
            resultados.replaceChildren(...nuevosResultados.childNodes);
            refreshResultRefs();
            if (confirmadas.length > 0 || texto) {
                applyFilters({ updateCount: false });
                if (cuentaTexto) {
                    catalogCount.textContent = cuentaTexto;
                }
            } else {
                applyFilters();
            }
            updateCards();
            updateSearchClear();
        } catch (error) {
            // Sin conexión: se conserva lo que ya se ve.
        }
    };

    const applyFilters = (options = {}) => {
        const updateCount = options.updateCount !== false;
        let visible = 0;
        cards.forEach((card) => {
            const matchesCategory =
                activeCategory === "todos" ||
                card.dataset.cat === activeCategory;
            card.hidden = !matchesCategory;
            if (matchesCategory) {
                visible += 1;
            }
        });

        if (updateCount) {
            catalogCount.textContent = String(visible);
        }
        if (catalogEmpty) {
            catalogEmpty.hidden = visible !== 0;
        }
        if (productGrid) {
            productGrid.hidden = visible === 0;
        }
        updateSearchClear();
    };

    const clearSearchText = (focus) => {
        search.value = "";
        updateSearchClear();
        clearTimeout(searchProgramada);
        searchFetch(search.value.trim());
        if (focus) {
            search.focus();
        }
    };

    const resetSearchState = (focus) => {
        clearTimeout(searchProgramada);
        confirmadas = [];
        drawBadges();
        search.value = "";
        updateSearchClear();
        searchFetch("");
        if (focus) {
            search.focus();
        }
    };

    const setCategory = (category, options = {}) => {
        activeCategory = category;
        catTabs.forEach((tab) => {
            const active = tab.dataset.cat === category;
            tab.classList.toggle("is-active", active);
            tab.setAttribute("aria-pressed", active ? "true" : "false");
        });
        if (options.search) {
            clearTimeout(searchProgramada);
            searchFetch(search.value.trim());
        } else {
            applyFilters();
        }
    };

    const applyColumns = () => {
        if (!productGrid) {
            return;
        }
        productGrid.style.setProperty("--cols", columns);
    };

    const setColumns = (value) => {
        columns = String(value);
        applyColumns();
        columnButtons.forEach((button) => {
            const active = button.dataset.cols === columns;
            button.classList.toggle("is-active", active);
            button.setAttribute("aria-pressed", active ? "true" : "false");
        });
        try {
            window.localStorage.setItem(columnsKey, columns);
        } catch (error) {
            /* La preferencia es opcional. */
        }
    };

    const hybridProductFor = (texto) => {
        const exacto = catalog.find(
            (producto) => producto.codigo && producto.codigo === texto
        );
        if (exacto) {
            return exacto;
        }
        const objetivo = normalize(texto);
        if (!objetivo) {
            return null;
        }
        const coincidencias = catalog.filter((producto) => {
            const enCategoria =
                activeCategory === "todos" ||
                producto.categoria_slug === activeCategory;
            return (
                enCategoria &&
                normalize(producto.nombre).includes(objetivo)
            );
        });
        return coincidencias.length === 1 ? coincidencias[0] : null;
    };

    const dismissSuccess = () => {
        if (!saleSuccess || saleSuccess.hidden) {
            return false;
        }
        saleSuccess.hidden = true;
        cartLive.hidden = false;
        clearPersisted();
        return true;
    };

    const applyFavoriteState = (button, product, favorito) => {
        button.classList.toggle("is-favorite", favorito);
        button.setAttribute("aria-pressed", favorito ? "true" : "false");
        button.setAttribute(
            "aria-label",
            favorito
                ? `Quitar ${product.nombre} de favoritos`
                : `Marcar ${product.nombre} como favorito`
        );
        const icon = button.querySelector("use");
        if (icon) {
            icon.setAttribute(
                "href",
                favorito ? "#i-star-filled" : "#i-star"
            );
        }
    };

    const toggleFavorite = async (button) => {
        const id = button.dataset.favorito;
        const product = byId.get(String(id));
        const url = button.dataset.favoritoUrl;
        const tokenInput = form.querySelector(
            'input[name="csrfmiddlewaretoken"]'
        );
        if (
            !product ||
            !url ||
            !tokenInput ||
            button.dataset.pending === "1"
        ) {
            return;
        }
        button.dataset.pending = "1";
        try {
            const response = await window.fetch(url, {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "X-CSRFToken": tokenInput.value,
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                body: `csrfmiddlewaretoken=${encodeURIComponent(
                    tokenInput.value
                )}`,
            });
            if (!response.ok) {
                throw new Error("No se pudo cambiar el favorito.");
            }
            const data = await response.json();
            const favorito = Boolean(data.favorito);
            product.favorito = favorito;
            applyFavoriteState(button, product, favorito);
        } catch (error) {
            /* Si falla el servidor, la estrella queda como estaba. */
        } finally {
            delete button.dataset.pending;
        }
    };

    /* Eventos del catálogo */

    search.addEventListener("input", () => {
        updateSearchClear();
        clearTimeout(searchProgramada);
        searchProgramada = window.setTimeout(() => {
            searchFetch(search.value.trim());
        }, 200);
    });

    search.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            if (search.value) {
                event.preventDefault();
                clearSearchText(true);
            } else {
                search.blur();
            }
            return;
        }
        if (event.key !== "Backspace" || search.value !== "") {
            return;
        }
        event.preventDefault();
        clearTimeout(searchProgramada);
        confirmadas = [];
        drawBadges();
        search.value = "";
        updateSearchClear();
        searchFetch("");
    });

    if (searchForm) {
        searchForm.addEventListener("submit", (event) => {
            event.preventDefault();
            clearTimeout(searchProgramada);
            const texto = search.value.trim();
            const productoParaAgregar = texto
                ? hybridProductFor(texto)
                : null;
            if (texto) {
                confirmadas = confirmadas.filter(
                    (busqueda) => busqueda !== texto
                );
                confirmadas.push(texto);
                drawBadges();
            }
            search.value = "";
            updateSearchClear();
            searchFetch("");
            if (productoParaAgregar) {
                const agregado = addProduct(productoParaAgregar.id, {
                    focus: { type: "search" },
                    announce: true,
                });
                if (!agregado) {
                    search.focus();
                }
            } else {
                search.focus();
            }
        });
    }

    searchClear.addEventListener("click", () => clearSearchText(true));

    catTabs.forEach((tab) => {
        tab.addEventListener("click", () => {
            const category = tab.dataset.cat;
            if (category === activeCategory) {
                return;
            }
            setCategory(category, { search: isSearchActive() });
        });
    });

    columnButtons.forEach((button) => {
        button.addEventListener("click", () => {
            setColumns(button.dataset.cols);
        });
    });

    resultados.addEventListener("click", (event) => {
        const pageLink = event.target.closest(
            ".catalog-pagination a.pagination-link"
        );
        if (pageLink) {
            if (isSearchActive()) {
                event.preventDefault();
                const destino = new URL(
                    pageLink.href,
                    window.location.href
                );
                const page = destino.searchParams.get("page") || "1";
                clearTimeout(searchProgramada);
                if (window.history && window.history.replaceState) {
                    window.history.replaceState(
                        null,
                        "",
                        destino.pathname + destino.search
                    );
                }
                searchFetch(search.value.trim(), { page });
            }
            return;
        }
        if (event.target.closest("#clear-filters")) {
            confirmadas = [];
            drawBadges();
            search.value = "";
            updateSearchClear();
            setCategory("todos");
            search.focus();
            return;
        }
        const favorite = event.target.closest("[data-favorito]");
        if (favorite) {
            toggleFavorite(favorite);
            return;
        }
        const add = event.target.closest("[data-add]");
        if (add) {
            addProduct(add.dataset.add, {
                focus: { type: "card", id: add.dataset.add },
            });
            return;
        }
        const step = event.target.closest(".step-btn");
        if (!step) {
            return;
        }
        const id = step.dataset.id;
        const delta = Number(step.dataset.step);
        changeQuantity(id, delta, {
            focus: { type: "card", id },
        });
    });

    cartItems.addEventListener("click", (event) => {
        const remove = event.target.closest("[data-remove]");
        if (remove) {
            removeProduct(remove.dataset.remove);
            return;
        }
        const step = event.target.closest(".step-btn");
        if (!step) {
            return;
        }
        const id = step.dataset.id;
        const delta = Number(step.dataset.step);
        changeQuantity(id, delta, {
            focus: { type: "cart-step", id, step: delta },
        });
    });

    cartClear.addEventListener("click", () => clearCart(true));

    form.addEventListener("submit", (event) => {
        if (!canPay) {
            event.preventDefault();
            return;
        }
        if (form.dataset.submitting === "1") {
            event.preventDefault();
            return;
        }
        form.dataset.submitting = "1";
        payBtn.disabled = true;
        const label = payBtn.querySelector("span");
        if (label) {
            label.textContent = "Cobrando…";
        }
    });

    if (newSale) {
        newSale.addEventListener("click", () => {
            dismissSuccess();
            clearPersisted();
            renderCart({ focus: { type: "search" } });
        });
    }

    document.addEventListener("keydown", (event) => {
        const target = event.target;
        const typing =
            target instanceof HTMLElement &&
            (target.tagName === "INPUT" ||
                target.tagName === "TEXTAREA" ||
                target.isContentEditable);

        if (event.key === "F2") {
            event.preventDefault();
            search.focus();
            search.select();
            return;
        }

        if (event.key === "F4") {
            event.preventDefault();
            if (saleSuccess && !saleSuccess.hidden) {
                dismissSuccess();
                search.focus();
                return;
            }
            if (!payBtn.disabled) {
                payBtn.focus();
            } else {
                search.focus();
            }
            return;
        }

        if (event.key === "/" && !typing) {
            event.preventDefault();
            search.focus();
            return;
        }

        if (event.key === "Escape" && !typing && search.value) {
            clearSearchText(true);
        }
    });

    /* Estado inicial */

    const storedColumns = (() => {
        try {
            return window.localStorage.getItem(columnsKey);
        } catch (error) {
            return null;
        }
    })();
    if (["2", "3", "4"].includes(storedColumns)) {
        setColumns(storedColumns);
    }

    if (cartRail && "IntersectionObserver" in window) {
        const observer = new IntersectionObserver(
            (entries) => {
                cartInView = entries.some((entry) => entry.isIntersecting);
                updateMobileBar();
            },
            { threshold: 0.15 }
        );
        observer.observe(cartRail);
    }

    const onCompactChange = () => updateMobileBar();
    if (compactMedia.addEventListener) {
        compactMedia.addEventListener("change", onCompactChange);
    } else if (compactMedia.addListener) {
        compactMedia.addListener(onCompactChange);
    }

    if (confirmadas.length > 0) {
        search.value = "";
    }
    refreshResultRefs();
    drawBadges();
    updateSearchClear();
    hydrate();
    if (isSearchActive()) {
        applyFilters({ updateCount: false });
    } else {
        applyFilters();
    }
    renderCart();
})();
