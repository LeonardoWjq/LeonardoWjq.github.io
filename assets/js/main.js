(function () {
  "use strict";

  /* 1. Theme Toggle (Warm Light / Warm Dark)
     ------------------------------------------------------------------------ */
  const themeBtn = document.getElementById("theme-toggle");
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme");
      const next = current === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      try {
        localStorage.setItem("jw-theme", next);
      } catch (e) {}
    });
  }

  /* 2. Mobile Menu Toggle
     ------------------------------------------------------------------------ */
  const menuBtn = document.getElementById("mobile-menu-btn");
  const mobileDrawer = document.getElementById("mobile-drawer");
  if (menuBtn && mobileDrawer) {
    menuBtn.addEventListener("click", () => {
      const open = mobileDrawer.classList.toggle("is-open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
  }

  /* 3. News Timeline Expand / Collapse
     ------------------------------------------------------------------------ */
  const newsExpandBtn = document.getElementById("news-expand-btn");
  if (newsExpandBtn) {
    const extraRows = document.querySelectorAll(".news-row[data-extra='true']");
    let expanded = false;
    newsExpandBtn.addEventListener("click", () => {
      expanded = !expanded;
      extraRows.forEach((row) => row.classList.toggle("is-collapsed", !expanded));
      newsExpandBtn.textContent = expanded
        ? "Show fewer updates"
        : newsExpandBtn.dataset.collapsedLabel || "Show earlier updates";
      newsExpandBtn.setAttribute("aria-expanded", String(expanded));
    });
  }

  /* 4. Publication Abstract & BibTeX Drawers + 1-Click Copy
     ------------------------------------------------------------------------ */
  document.addEventListener("click", (event) => {
    const toggleBtn = event.target.closest("[data-drawer-target]");
    if (toggleBtn) {
      const targetId = toggleBtn.getAttribute("data-drawer-target");
      const drawer = document.getElementById(targetId);
      if (!drawer) return;

      const pubItem = toggleBtn.closest(".pub-item");
      const wasOpen = drawer.classList.contains("is-open");

      if (pubItem) {
        pubItem.querySelectorAll(".pub-drawer.is-open").forEach((el) => {
          el.classList.remove("is-open");
        });
        pubItem.querySelectorAll("[data-drawer-target]").forEach((btn) => {
          btn.setAttribute("aria-expanded", "false");
        });
      }

      if (!wasOpen) {
        drawer.classList.add("is-open");
        toggleBtn.setAttribute("aria-expanded", "true");
      }
      return;
    }

    const copyBtn = event.target.closest("[data-copy-target]");
    if (copyBtn) {
      const codeEl = document.getElementById(copyBtn.getAttribute("data-copy-target"));
      if (!codeEl) return;
      const text = codeEl.textContent || "";

      const confirmCopy = () => {
        const original = copyBtn.textContent;
        copyBtn.textContent = "Copied ✓";
        copyBtn.classList.add("is-copied");
        setTimeout(() => {
          copyBtn.textContent = original;
          copyBtn.classList.remove("is-copied");
        }, 1600);
      };

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(confirmCopy).catch(() => {
          fallbackCopy(text);
          confirmCopy();
        });
      } else {
        fallbackCopy(text);
        confirmCopy();
      }
    }
  });

  function fallbackCopy(text) {
    const area = document.createElement("textarea");
    area.value = text;
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    try {
      document.execCommand("copy");
    } catch (e) {}
    document.body.removeChild(area);
  }

  /* 5. Publications Page Interactive Filtering & Search
     ------------------------------------------------------------------------ */
  const pubArchive = document.getElementById("pub-archive");
  if (pubArchive) {
    const items = Array.from(pubArchive.querySelectorAll(".pub-item"));
    const categoryBtns = Array.from(document.querySelectorAll("[data-filter-category]"));
    const countStatus = document.getElementById("pub-count-status");
    const emptyState = document.getElementById("pub-empty");

    let activeCategory = "all";

    function applyFilters() {
      let visibleCount = 0;

      items.forEach((item) => {
        const cat = item.dataset.category || "";
        const show = activeCategory === "all" || cat === activeCategory;
        item.classList.toggle("is-hidden", !show);
        if (show) visibleCount += 1;
      });

      if (countStatus) {
        countStatus.textContent =
          visibleCount === items.length
            ? `Showing all ${items.length} publications`
            : `Showing ${visibleCount} of ${items.length} publications`;
      }
      if (emptyState) {
        emptyState.classList.toggle("is-visible", visibleCount === 0);
      }
    }

    categoryBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeCategory = btn.getAttribute("data-filter-category") || "all";
        categoryBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
        applyFilters();
      });
    });
  }

  /* 6. Cooking Gallery Lightbox (Misc Page)
     ------------------------------------------------------------------------ */
  const galleryTriggers = Array.from(document.querySelectorAll("[data-lightbox-src]"));
  if (galleryTriggers.length > 0) {
    const lightbox = document.createElement("div");
    lightbox.className = "lightbox";
    lightbox.setAttribute("role", "dialog");
    lightbox.setAttribute("aria-modal", "true");
    lightbox.setAttribute("aria-label", "Image preview");
    lightbox.innerHTML = `
      <button type="button" class="lightbox-close" aria-label="Close preview">✕</button>
      <button type="button" class="lightbox-nav lightbox-prev" aria-label="Previous photo">‹</button>
      <div class="lightbox-dialog">
        <img class="lightbox-img" src="" alt="">
        <p class="lightbox-caption"></p>
      </div>
      <button type="button" class="lightbox-nav lightbox-next" aria-label="Next photo">›</button>
    `;
    document.body.appendChild(lightbox);

    const imgEl = lightbox.querySelector(".lightbox-img");
    const capEl = lightbox.querySelector(".lightbox-caption");
    const closeBtn = lightbox.querySelector(".lightbox-close");
    const prevBtn = lightbox.querySelector(".lightbox-prev");
    const nextBtn = lightbox.querySelector(".lightbox-next");
    let currentIdx = 0;

    function openLightbox(index) {
      currentIdx = (index + galleryTriggers.length) % galleryTriggers.length;
      const trigger = galleryTriggers[currentIdx];
      imgEl.src = trigger.getAttribute("data-lightbox-src") || "";
      imgEl.alt = trigger.getAttribute("data-lightbox-alt") || "";
      capEl.textContent = trigger.getAttribute("data-lightbox-caption") || "";
      lightbox.classList.add("is-open");
      document.body.style.overflow = "hidden";
      closeBtn.focus();
    }

    function closeLightbox() {
      lightbox.classList.remove("is-open");
      document.body.style.overflow = "";
    }

    galleryTriggers.forEach((btn, idx) => {
      btn.addEventListener("click", () => openLightbox(idx));
    });

    closeBtn.addEventListener("click", closeLightbox);
    prevBtn.addEventListener("click", () => openLightbox(currentIdx - 1));
    nextBtn.addEventListener("click", () => openLightbox(currentIdx + 1));

    lightbox.addEventListener("click", (e) => {
      if (e.target === lightbox) closeLightbox();
    });

    document.addEventListener("keydown", (e) => {
      if (!lightbox.classList.contains("is-open")) return;
      if (e.key === "Escape") closeLightbox();
      if (e.key === "ArrowLeft") openLightbox(currentIdx - 1);
      if (e.key === "ArrowRight") openLightbox(currentIdx + 1);
    });
  }
})();
