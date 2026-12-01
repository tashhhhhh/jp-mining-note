/*
 * Copy selected back-side sentence text without furigana.
 * This listener is replaced when a new card is rendered so handlers do not accumulate.
 */
(function () {
  var handlerKey = "__jpmnSentenceCopyWithoutFurigana";

  if (window[handlerKey]) {
    document.removeEventListener("copy", window[handlerKey]);
  }

  var sentence = document.getElementById("full_sentence");
  if (!sentence) return;

  window[handlerKey] = function (event) {
    /* Do nothing after this card's sentence has been replaced. */
    if (document.getElementById("full_sentence") !== sentence) return;

    var selection = window.getSelection();

    if (
      !selection ||
      selection.isCollapsed ||
      !selection.rangeCount ||
      !event.clipboardData
    ) {
      return;
    }

    /*
     * rt/rp: ruby readings and fallback parentheses.
     * The other selectors exclude auxiliary AJT/KOTU annotation
     * content if those add-ons insert it into this sentence.
     */
    var exclude = "rt, rp, .ajt__info_popup, visual";
    var pieces = [];

    for (var i = 0; i < selection.rangeCount; i++) {
      var range = selection.getRangeAt(i);
      var common = range.commonAncestorContainer;

      /*
       * Only customize copying when the selection is entirely
       * inside the back-side sentence. Other card sections retain
       * their normal copy behavior.
       */
      if (!sentence.contains(common)) return;

      var element = common.nodeType === 1
        ? common
        : common.parentElement;

      /* Handle a selection entirely within annotation text. */
      if (element && element.closest(exclude)) {
        pieces.push("");
        continue;
      }

      /*
       * Work on a detached copy of the selected content.
       * The displayed card is never modified.
       */
      var fragment = range.cloneContents();

      fragment.querySelectorAll(exclude).forEach(function (node) {
        node.remove();
      });

      /* Preserve explicit line breaks in the selected sentence. */
      fragment.querySelectorAll("br").forEach(function (node) {
        node.replaceWith(document.createTextNode("\n"));
      });

      pieces.push(fragment.textContent);
    }

    event.clipboardData.setData("text/plain", pieces.join("\n"));
    event.preventDefault();
  };

  document.addEventListener("copy", window[handlerKey]);
})();

/*
 * On Anki mobile, preserve visible furigana while excluding it from native
 * text selection. This leaves desktop rendering untouched.
 */
(function () {
  var observerKey = "__jpmnMobileFuriganaObserver";

  /* Avoid accumulating observers as Anki displays new cards. */
  if (window[observerKey]) {
    window[observerKey].disconnect();
    window[observerKey] = null;
  }

  var sentence = document.getElementById("full_sentence");

  /* Only change the sentence on platforms using Anki's .mobile class. */
  if (!sentence || !sentence.closest(".mobile")) return;

  function convertReadings() {
    sentence.querySelectorAll("rt").forEach(function (rt) {
      /*
       * An already-converted reading has no text children.
       * Its visible reading comes from the CSS below.
       */
      if (!rt.textContent.length) return;

      rt.setAttribute("data-mobile-reading", rt.textContent);
      rt.textContent = "";
    });

    /* Remove ruby fallback parentheses, if any are present. */
    sentence.querySelectorAll("rp").forEach(function (rp) {
      rp.remove();
    });
  }

  function initialize() {
    /* Ignore a delayed callback belonging to an old card. */
    if (document.getElementById("full_sentence") !== sentence) return;

    sentence.classList.add("mobile-clean-furigana");
    convertReadings();

    /*
     * Handle readings inserted or rewritten later by add-ons.
     * Only this sentence is observed—not the entire card.
     */
    var observer = new MutationObserver(convertReadings);

    observer.observe(sentence, {
      childList: true,
      subtree: true,
      characterData: true
    });

    window[observerKey] = observer;
  }

  /*
   * Allow earlier DOMContentLoaded handlers, including AJT's,
   * to finish processing the original ruby markup first.
   */
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialize, {
      once: true
    });
  } else {
    initialize();
  }
})();
