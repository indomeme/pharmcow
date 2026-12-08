document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("upload-form");
  if (!form) return;

  const dropzone = document.getElementById("dropzone");
  const vcfInput = document.getElementById("vcf-input");
  if (dropzone && vcfInput) {
    ["dragenter", "dragover"].forEach((name) => {
      dropzone.addEventListener(name, (event) => {
        event.preventDefault();
        dropzone.classList.add("dragging");
      });
    });
    ["dragleave", "drop"].forEach((name) => {
      dropzone.addEventListener(name, (event) => {
        event.preventDefault();
        dropzone.classList.remove("dragging");
      });
    });
    dropzone.addEventListener("drop", (event) => {
      if (event.dataTransfer?.files?.length) {
        vcfInput.files = event.dataTransfer.files;
      }
    });
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const error = document.getElementById("form-error");
    const button = document.getElementById("upload-button");
    error.textContent = "";
    button.disabled = true;
    button.textContent = "Uploading…";

    try {
      const response = await fetch("/runs", { method: "POST", body: new FormData(form) });
      const body = await response.json();
      if (!response.ok) {
        const detail = body.detail || body;
        error.textContent = detail.message || detail.code || "Upload failed";
        return;
      }
      window.location.href = `/runs/${body.run_id}`;
    } catch (err) {
      error.textContent = "Network error while uploading.";
    } finally {
      button.disabled = false;
      button.textContent = "Upload and run";
    }
  });
});
