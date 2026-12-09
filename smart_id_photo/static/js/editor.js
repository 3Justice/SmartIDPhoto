(function () {
    const root = document.getElementById("editor");
    if (!root) return;

    const fileInput = document.getElementById("fileInput");
    const dropZone = document.getElementById("dropZone");
    const previewImage = document.getElementById("previewImage");
    const previewPlaceholder = document.getElementById("previewPlaceholder");
    const previewLoading = document.getElementById("previewLoading");
    const processButton = document.getElementById("processButton");
    const downloadButton = document.getElementById("downloadButton");
    const statusText = document.getElementById("statusText");
    const sourceName = document.getElementById("sourceName");
    const balanceValue = document.getElementById("balancePillValue");

    let hasSource = Boolean(root.dataset.sourceUrl);
    let hasResult = Boolean(root.dataset.resultUrl);

    function setStatus(message, type) {
        statusText.textContent = message;
        statusText.classList.remove("is-error", "is-success");
        if (type) statusText.classList.add(`is-${type}`);
    }

    function setBusy(busy) {
        processButton.disabled = busy || !hasSource;
        downloadButton.disabled = busy || !hasResult;
        fileInput.disabled = busy;
        previewLoading.classList.toggle("is-hidden", !busy);
        processButton.querySelector(".button-label").textContent = busy
            ? "正在处理"
            : "生成证件照";
        processButton.querySelector(".button-spinner").classList.toggle(
            "is-hidden",
            !busy
        );
    }

    function updateBalance(value) {
        if (value === null || value === undefined || isNaN(Number(value))) return;
        balanceValue.textContent = Number(value).toFixed(2);
    }

    function showPreview(url) {
        previewImage.src = url;
        previewImage.classList.remove("is-hidden");
        previewPlaceholder.classList.add("is-hidden");
    }

    function markSource(url, name) {
        hasSource = true;
        hasResult = false;
        showPreview(url);
        sourceName.textContent = name || "已选择图片";
        downloadButton.disabled = true;
        processButton.disabled = false;
    }

    async function readJson(response) {
        const type = response.headers.get("content-type") || "";
        if (!type.includes("application/json")) {
            throw new Error("服务器返回了非预期响应");
        }
        return response.json();
    }

    async function uploadFile(file) {
        if (!file) return;
        const form = new FormData();
        form.append("file", file);
        setBusy(true);
        setStatus("正在上传图片…");
        try {
            const response = await fetch(root.dataset.uploadUrl, {
                method: "POST",
                body: form,
                headers: { "X-Requested-With": "fetch" },
            });
            const data = await readJson(response);
            if (!response.ok) throw new Error(data.error || "上传失败");
            markSource(data.preview_url, data.filename);
            setStatus("图片已上传，可以生成证件照了。", "success");
        } catch (error) {
            setStatus(error.message, "error");
        } finally {
            setBusy(false);
            if (fileInput) fileInput.value = "";
        }
    }

    async function useSample(name) {
        setBusy(true);
        setStatus("正在载入示例图片…");
        try {
            const response = await fetch(root.dataset.sampleUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-Requested-With": "fetch",
                },
                body: JSON.stringify({ name }),
            });
            const data = await readJson(response);
            if (!response.ok) throw new Error(data.error || "载入示例失败");
            markSource(data.preview_url, data.filename);
            setStatus("示例图片已载入，可以开始生成。", "success");
        } catch (error) {
            setStatus(error.message, "error");
        } finally {
            setBusy(false);
        }
    }

    function selectedValues() {
        const color = root.querySelector('input[name="color"]:checked');
        const size = root.querySelector('input[name="size"]:checked');
        const cloth = root.querySelector('input[name="cloth"]:checked');
        const beautify = Array.from(
            root.querySelectorAll('input[name="beautify"]:checked')
        ).map((input) => input.value);
        return {
            color: color ? color.value : "white",
            size: size ? size.value : "one_inch",
            beautify,
            cloth: cloth ? cloth.value || null : null,
        };
    }

    async function generatePhoto() {
        if (!hasSource) {
            setStatus("请先上传图片或选择示例。", "error");
            return;
        }
        setBusy(true);
        setStatus("正在生成证件照，首次处理可能需要较长时间…");
        try {
            const response = await fetch(root.dataset.processUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-Requested-With": "fetch",
                },
                body: JSON.stringify(selectedValues()),
            });
            const data = await readJson(response);
            if (!response.ok) throw new Error(data.error || "生成失败");
            hasResult = true;
            showPreview(data.preview_url);
            downloadButton.disabled = false;
            updateBalance(data.balance);
            setStatus("证件照已生成，可以下载了。", "success");
        } catch (error) {
            setStatus(error.message, "error");
        } finally {
            setBusy(false);
        }
    }

    async function downloadPhoto() {
        if (!hasResult) return;
        downloadButton.disabled = true;
        setStatus("正在准备下载…");
        try {
            const response = await fetch(root.dataset.downloadUrl, {
                headers: { "X-Requested-With": "fetch" },
            });
            if (!response.ok) {
                const data = await readJson(response);
                throw new Error(data.error || "下载失败");
            }
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            const anchor = document.createElement("a");
            anchor.href = url;
            anchor.download = "smart_id_photo.jpg";
            document.body.appendChild(anchor);
            anchor.click();
            anchor.remove();
            URL.revokeObjectURL(url);
            updateBalance(response.headers.get("X-Balance-Left"));
            setStatus(`已下载，余额扣除 ${root.dataset.downloadCost || 10}。`, "success");
        } catch (error) {
            setStatus(error.message, "error");
        } finally {
            downloadButton.disabled = !hasResult;
        }
    }

    if (fileInput) {
        fileInput.addEventListener("change", function () {
            uploadFile(fileInput.files && fileInput.files[0]);
        });
    }

    root.querySelectorAll("[data-sample]").forEach(function (button) {
        button.addEventListener("click", function () {
            useSample(button.dataset.sample);
        });
    });

    processButton.addEventListener("click", generatePhoto);
    downloadButton.addEventListener("click", downloadPhoto);

    if (dropZone) {
        ["dragenter", "dragover"].forEach(function (eventName) {
            dropZone.addEventListener(eventName, function (event) {
                event.preventDefault();
                dropZone.classList.add("is-dragging");
            });
        });
        ["dragleave", "drop"].forEach(function (eventName) {
            dropZone.addEventListener(eventName, function (event) {
                event.preventDefault();
                dropZone.classList.remove("is-dragging");
            });
        });
        dropZone.addEventListener("drop", function (event) {
            const file = event.dataTransfer.files && event.dataTransfer.files[0];
            uploadFile(file);
        });
        dropZone.addEventListener("click", function () {
            if (!hasSource && fileInput) fileInput.click();
        });
    }

    processButton.disabled = !hasSource;
    downloadButton.disabled = !hasResult;
    if (hasResult) {
        setStatus("已加载上次生成的结果，可以继续调整或下载。", "success");
    } else if (hasSource) {
        setStatus("已加载上次上传的图片，可以生成证件照。");
    }
})();
