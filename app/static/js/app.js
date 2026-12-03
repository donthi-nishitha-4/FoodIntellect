function setButtonLoading(button, isLoading, loadingText, defaultHtml) {
    if (!button) return;
    if (isLoading) {
        button.disabled = true;
        button.dataset.defaultHtml = defaultHtml || button.innerHTML;
        button.innerHTML = `<span class="loading-dot" aria-hidden="true"></span> ${loadingText}`;
    } else {
        button.disabled = false;
        button.innerHTML = button.dataset.defaultHtml || defaultHtml || button.innerHTML;
    }
}

function showFormFeedback(form, message) {
    let el = form.querySelector(".inline-feedback");
    if (!el) {
        el = document.createElement("p");
        el.className = "inline-feedback";
        el.setAttribute("role", "alert");
        form.appendChild(el);
    }
    el.textContent = message;
    el.style.display = message ? "block" : "none";
}

document.getElementById("barcodeForm").addEventListener("submit", async function (e) {
    e.preventDefault();
    const form = this;
    const btn = form.querySelector("button[type='submit']");
    const barcode = document.getElementById("barcode").value.trim();
    if (!barcode) return;

    showFormFeedback(form, "");
    setButtonLoading(btn, true, "Looking up product…");

    try {
        const formData = new FormData();
        formData.append("barcode", barcode);
        const response = await fetch("/api/ingest/barcode", {
            method: "POST",
            body: formData
        });

        const data = await response.json();
        if (response.ok && data.success && data.product) {
            setButtonLoading(btn, true, "Analyzing ingredients…");
            await analyzeProduct(data.product);
        } else {
            showFormFeedback(form, data.detail || data.message || "Could not look up that barcode.");
            setButtonLoading(btn, false);
        }
    } catch (err) {
        showFormFeedback(form, "Network error while scanning barcode. Please try again.");
        setButtonLoading(btn, false);
    }
});


document.getElementById("imageForm").addEventListener("submit", async function (e) {
    e.preventDefault();
    const form = this;
    const btn = form.querySelector("button[type='submit']");
    const fileInput = document.getElementById("foodImage");
    const image = fileInput.files[0];
    if (!image) return;

    showFormFeedback(form, "");
    setButtonLoading(btn, true, "Reading food label…");

    try {
        const formData = new FormData();
        formData.append("image", image);
        const response = await fetch("/api/ingest/image", {
            method: "POST",
            body: formData
        });
        const data = await response.json();

        if (response.ok && data.success && data.product) {
            setButtonLoading(btn, true, "Analyzing ingredients…");
            await analyzeProduct(data.product);
        } else {
            showFormFeedback(form, data.detail || data.message || "Could not extract ingredients from this image.");
            setButtonLoading(btn, false);
        }
    } catch (err) {
        showFormFeedback(form, "Network error while uploading label. Please try again.");
        setButtonLoading(btn, false);
    }
});


async function analyzeProduct(product) {
    const userId = localStorage.getItem("food_intellect_user_id");
    if (userId) {
        product.user_id = userId;
    }

    const response = await fetch("/api/analyze/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(product)
    });

    if (!response.ok) {
        throw new Error("Analysis request failed");
    }

    const data = await response.json();
    sessionStorage.setItem("analysis", JSON.stringify(data));
    window.location.href = "/result";
}