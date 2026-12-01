/* Small, dependency-free enhancements. The page works without this file. */

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

/* Footer year */
$$("[data-year]").forEach((el) => {
  el.textContent = new Date().getFullYear();
});

/* Copy the email address, with a graceful fallback */
const copyButton = $("[data-copy]");
const copyStatus = $(".copy-status");

async function copyText(text) {
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }

  const field = document.createElement("textarea");
  field.value = text;
  field.setAttribute("readonly", "");
  field.style.position = "fixed";
  field.style.opacity = "0";
  document.body.append(field);
  field.select();
  const ok = document.execCommand("copy");
  field.remove();
  if (!ok) throw new Error("Copy command failed");
}

if (copyButton) {
  copyButton.addEventListener("click", async () => {
    const label = $("[data-copy-label]", copyButton);
    try {
      await copyText(copyButton.dataset.copy);
      if (label) label.textContent = "Copied ✓";
      if (copyStatus) copyStatus.textContent = "Email copied — talk soon.";
      copyButton.classList.add("is-copied");
      window.setTimeout(() => {
        if (label) label.textContent = "Copy email";
        if (copyStatus) copyStatus.textContent = "";
        copyButton.classList.remove("is-copied");
      }, 2600);
    } catch {
      if (copyStatus) copyStatus.textContent = "Could not copy — the address is above.";
    }
  });
}

/* Mobile menu: keep ARIA state in sync and close after choosing a link */
const menu = $("#mobile-menu");
const menuButton = $(".menu-btn");

if (menu && menuButton) {
  menu.addEventListener("toggle", (event) => {
    menuButton.setAttribute("aria-expanded", String(event.newState === "open"));
  });

  $$("a", menu).forEach((link) => {
    link.addEventListener("click", () => {
      if (menu.matches(":popover-open")) menu.hidePopover();
    });
  });

  const desktop = window.matchMedia("(min-width: 901px)");
  desktop.addEventListener("change", (event) => {
    if (event.matches && menu.matches(":popover-open")) menu.hidePopover();
  });
}

/* Highlight the section currently being read */
const navLinks = $$(".nav a");
const sections = $$("main section[id]").filter((section) =>
  navLinks.some((link) => link.hash === `#${section.id}`)
);

if (navLinks.length && sections.length) {
  let queued = false;

  const updateCurrent = () => {
    queued = false;
    const marker = window.scrollY + window.innerHeight * 0.32;
    let currentId = "";

    for (const section of sections) {
      if (section.offsetTop <= marker) currentId = section.id;
    }

    navLinks.forEach((link) => {
      if (currentId && link.hash === `#${currentId}`) {
        link.setAttribute("aria-current", "true");
      } else {
        link.removeAttribute("aria-current");
      }
    });
  };

  const requestUpdate = () => {
    if (queued) return;
    queued = true;
    window.requestAnimationFrame(updateCurrent);
  };

  updateCurrent();
  window.addEventListener("scroll", requestUpdate, { passive: true });
  window.addEventListener("resize", requestUpdate);
}
