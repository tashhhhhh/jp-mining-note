// Phones have no hover. A tap opens one related-card list and keeps it
// inside the screen. A mouse on a wide window keeps the existing hover.
function jpmnUseTapTooltips() {
  if (typeof isMobile === "function" && isMobile()) {
    return true;
  }
  if (typeof window.matchMedia !== "function") {
    return false;
  }
  return window.matchMedia("(hover: none), (max-width: 850px)").matches;
}

function jpmnPlaceTapTooltip(opener) {
  const wrapper = opener.nextElementSibling;
  if (!wrapper || !wrapper.classList.contains("hover-tooltip-wrapper")) {
    return;
  }
  wrapper.style.transform = "";
  const rect = wrapper.getBoundingClientRect();
  const openerRect = opener.getBoundingClientRect();
  const margin = 8;
  const maxRight = window.innerWidth - margin;
  const maxBottom = window.innerHeight - margin;

  function fit(shiftX, shiftY) {
    let x = shiftX;
    let y = shiftY;
    if (rect.right + x > maxRight) {
      x -= rect.right + x - maxRight;
    }
    if (rect.left + x < margin) {
      x += margin - (rect.left + x);
    }
    if (rect.bottom + y > maxBottom) {
      y -= rect.bottom + y - maxBottom;
    }
    if (rect.top + y < margin) {
      y += margin - (rect.top + y);
    }
    return [x, y];
  }

  function covers(shiftX, shiftY) {
    const left = rect.left + shiftX;
    const top = rect.top + shiftY;
    const cx = openerRect.left + openerRect.width / 2;
    const cy = openerRect.top + openerRect.height / 2;
    return cx >= left && cx <= left + rect.width && cy >= top && cy <= top + rect.height;
  }

  let [shiftX, shiftY] = fit(0, 0);
  if (covers(shiftX, shiftY)) {
    const below = fit(0, openerRect.bottom + margin - rect.top);
    const above = fit(0, openerRect.top - margin - rect.height - rect.top);
    if (!covers(below[0], below[1])) {
      shiftX = below[0];
      shiftY = below[1];
    } else if (!covers(above[0], above[1])) {
      shiftX = above[0];
      shiftY = above[1];
    }
  }

  const parts = [];
  if (shiftX !== 0) {
    parts.push("translateX(" + shiftX + "px)");
  }
  if (shiftY !== 0) {
    parts.push("translateY(" + shiftY + "px)");
  }
  wrapper.style.transform = parts.join(" ");
}

function jpmnInstallTapTooltips() {
  if (!jpmnUseTapTooltips()) {
    return;
  }
  const root = document.documentElement;
  root.classList.add("tap-tooltips");
  if (root.dataset.tapTooltips === "1") {
    return;
  }
  root.dataset.tapTooltips = "1";
  document.addEventListener("click", (event) => {
    const target = event.target instanceof Element ? event.target : event.target.parentElement;
    if (!target) {
      return;
    }
    const opener = target.closest(".hover-text");
    const inTooltip = target.closest(".hover-tooltip");
    if (inTooltip && !opener) {
      return;
    }
    document.querySelectorAll(".hover-text--frozen").forEach((el) => {
      if (el !== opener) {
        el.classList.remove("hover-text--frozen");
        if (el.nextElementSibling) {
          el.nextElementSibling.style.transform = "";
        }
      }
    });
    if (!opener) {
      return;
    }
    opener.classList.toggle("hover-text--frozen");
    if (opener.classList.contains("hover-text--frozen")) {
      jpmnPlaceTapTooltip(opener);
    } else if (opener.nextElementSibling) {
      opener.nextElementSibling.style.transform = "";
    }
  });
}
