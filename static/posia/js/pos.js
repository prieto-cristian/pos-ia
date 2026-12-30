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
    const searchClear = document.getElementById("search-clear");
    const productGrid = document.getElementById("product-grid");
    const catalogCount = document.getElementById("catalog-count");
    const catalogEmpty = document.getElementById("catalog-empty");
    const clearFilters = document.getElementById("clear-filters");
    const cards = Array.from(document.querySelectorAll(".product-card"));
    const catTabs = Array.from(document.querySelectorAll(".cat-tab"));
    const columnButtons = Array.from(
        document.querySelectorAll(".segmented-btn")
    );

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

    let activeCategory = "todos";
    let query = "";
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

    cards.forEach((card) => {
        card.dataset.search = normalize(
            `${card.dataset.name} ${card.dataset.code}`
        );
    });

    const emptyTitle = catalogEmpty.querySelector(".empty-title");
    const emptyTitleDefault = emptyTitle.textContent;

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

        if (options.clearSearch) {
            search.value = "";
            query = "";
            applyFilters();
        }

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

    const applyFilters = () => {
        let visible = 0;
        cards.forEach((card) => {
            const matchesCategory =
                activeCategory === "todos" ||
                card.dataset.cat === activeCategory;
            const matchesQuery =
                !query || card.dataset.search.includes(query);
            const show = matchesCategory && matchesQuery;
            card.hidden = !show;
            if (show) {
                visible += 1;
            }
        });

        catalogCount.textContent = String(visible);
        catalogEmpty.hidden = visible !== 0;
        productGrid.hidden = visible === 0;
        searchClear.hidden = !search.value;

        if (query) {
            emptyTitle.textContent = `Sin resultados para “${search.value.trim()}”`;
        } else {
            emptyTitle.textContent = emptyTitleDefault;
        }
    };

    const clearSearch = (focus) => {
        search.value = "";
        query = "";
        applyFilters();
        if (focus) {
            search.focus();
        }
    };

    const setCategory = (category) => {
        activeCategory = category;
        catTabs.forEach((tab) => {
            const active = tab.dataset.cat === category;
            tab.classList.toggle("is-active", active);
            tab.setAttribute("aria-pressed", active ? "true" : "false");
        });
        applyFilters();
    };

    const setColumns = (columns) => {
        const value = String(columns);
        productGrid.style.setProperty("--cols", value);
        columnButtons.forEach((button) => {
            const active = button.dataset.cols === value;
            button.classList.toggle("is-active", active);
            button.setAttribute("aria-pressed", active ? "true" : "false");
        });
        try {
            window.localStorage.setItem(columnsKey, value);
        } catch (error) {
            /* La preferencia es opcional. */
        }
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
        query = normalize(search.value);
        applyFilters();
    });

    search.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            if (search.value) {
                event.preventDefault();
                clearSearch(true);
            } else {
                search.blur();
            }
            return;
        }
        if (event.key !== "Enter") {
            return;
        }
        event.preventDefault();
        const raw = search.value.trim();
        if (!raw) {
            return;
        }
        const exact = catalog.find(
            (product) => product.codigo && product.codigo === raw
        );
        if (exact) {
            addProduct(exact.id, {
                clearSearch: true,
                focus: { type: "search" },
                announce: true,
            });
            return;
        }
        const visible = cards.filter((card) => !card.hidden);
        if (visible.length === 1) {
            addProduct(visible[0].dataset.productId, {
                clearSearch: true,
                focus: { type: "search" },
                announce: true,
            });
        } else if (visible.length > 1) {
            const first = visible[0].querySelector("[data-add]");
            if (first) {
                first.focus();
            }
        }
    });

    searchClear.addEventListener("click", () => clearSearch(true));

    clearFilters.addEventListener("click", () => {
        clearSearch(false);
        setCategory("todos");
        search.focus();
    });

    catTabs.forEach((tab) => {
        tab.addEventListener("click", () => setCategory(tab.dataset.cat));
    });

    columnButtons.forEach((button) => {
        button.addEventListener("click", () => {
            setColumns(button.dataset.cols);
        });
    });

    productGrid.addEventListener("click", (event) => {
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
            clearSearch(true);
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

    hydrate();
    applyFilters();
    renderCart();
})();
