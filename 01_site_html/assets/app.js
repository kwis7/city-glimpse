const progress = document.querySelector("[data-progress]");

if (progress) {
  const updateProgress = () => {
    const scrollTop = window.scrollY;
    const docHeight =
      document.documentElement.scrollHeight - window.innerHeight;
    const ratio = docHeight > 0 ? scrollTop / docHeight : 0;
    progress.style.transform = `scaleX(${Math.min(1, Math.max(0, ratio))})`;
  };

  updateProgress();
  window.addEventListener("scroll", updateProgress, { passive: true });
}

document.querySelectorAll("pre").forEach((block) => {
  const button = document.createElement("button");
  button.className = "copy-button";
  button.type = "button";
  button.textContent = "Copy";
  button.addEventListener("click", async () => {
    const text = block.innerText.replace(/^Copy\n/, "");
    await navigator.clipboard.writeText(text);
    button.textContent = "Copied";
    window.setTimeout(() => {
      button.textContent = "Copy";
    }, 1200);
  });
  block.style.position = "relative";
  button.style.position = "absolute";
  button.style.top = "10px";
  button.style.right = "10px";
  button.style.border = "1px solid rgba(255,255,255,.2)";
  button.style.borderRadius = "6px";
  button.style.padding = "5px 9px";
  button.style.color = "#e5edf8";
  button.style.background = "rgba(255,255,255,.08)";
  button.style.cursor = "pointer";
  block.prepend(button);
});
