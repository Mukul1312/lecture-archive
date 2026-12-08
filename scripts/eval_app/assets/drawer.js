/* The stop panel closes on a click outside it, on Escape, and on its x button. A click on the
   Lecture page's player does not close it.

   A click on something that opens a stop (a row of a stop list, the tape, a stop's words in the
   Lecture page's text) is left alone, so the panel moves straight to that stop instead of
   closing first. A stop's words are a button for the keyboard too: Enter or Space opens it. A
   click counts as outside only if the press began outside too, so selecting text in the panel
   never closes it.

   Closing goes through Dash's own store (dash_clientside.set_props). Removing the "open" class
   by hand would leave the store saying "open", and the next stop would then not open. Closing
   also clears the openers' selection, so the same row or dot opens its stop again. So does a
   click on a stop named in the panel's context, which moves the panel to that stop: the row the
   panel came from then opens its stop again too.

   Served from this machine like the stylesheet; it fetches nothing. */
(function () {
  "use strict";

  var OPENERS = ["stops-table", "pairs-table", "invented-table", "missing-table", "tape-graph"];
  var pressedOutside = false;

  function inside(target, id) {
    var element = document.getElementById(id);
    return !!element && element.contains(target);
  }

  function isOpen() {
    var drawer = document.getElementById("drawer");
    return !!drawer && drawer.classList.contains("open");
  }

  function opensAStop(target) {
    return !!(target.closest && target.closest(".lt-stop"));
  }

  // The Lecture page's player is used while a stop is open: a click on it is not "outside".
  function outside(target) {
    return !inside(target, "drawer") && !opensAStop(target) &&
      !inside(target, "lecture-audio-bar") &&
      !OPENERS.some(function (id) { return inside(target, id); });
  }

  function clearOpeners(set) {
    OPENERS.forEach(function (id) {
      if (document.getElementById(id)) {
        set(id, id === "tape-graph" ? {clickData: null} : {active_cell: null, selected_cells: []});
      }
    });
  }

  function close() {
    var set = window.dash_clientside && window.dash_clientside.set_props;
    if (!set) {
      return;
    }
    set("drawer", {className: "drawer"});
    clearOpeners(set);
  }

  document.addEventListener("mousedown", function (event) {
    pressedOutside = isOpen() && outside(event.target);
  }, true);

  document.addEventListener("click", function (event) {
    var set = window.dash_clientside && window.dash_clientside.set_props;
    if (inside(event.target, "drawer-close")) {
      close();
    } else if (set && event.target.closest && event.target.closest(".ctx-link")) {
      clearOpeners(set);
    } else if (pressedOutside && isOpen() && outside(event.target)) {
      close();
    }
    pressedOutside = false;
  }, true);

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && isOpen()) {
      close();
    } else if ((event.key === "Enter" || event.key === " ") && event.target.classList &&
               event.target.classList.contains("lt-stop")) {
      event.preventDefault();
      event.target.click();
    }
  });

  /* Chrome lays out a player's controls while the panel is still off screen, and on reopening it
     can keep them a sliver wide although the player itself is full width. Changing the player's
     width by a pixel makes Chrome lay them out again. So once the panel has slid in, each
     player is nudged. */
  var SLIDE_MS = 250;

  function refit() {
    document.querySelectorAll("#drawer audio").forEach(function (player) {
      player.style.width = "calc(100% - 1px)";
      requestAnimationFrame(function () {
        requestAnimationFrame(function () { player.style.width = ""; });
      });
    });
  }

  new MutationObserver(function (changes) {
    var opened = changes.some(function (change) {
      return change.target.id === "drawer" && change.target.classList.contains("open");
    });
    if (opened) {
      setTimeout(refit, SLIDE_MS);
    }
  }).observe(document.documentElement, {subtree: true, attributes: true,
                                        attributeFilter: ["class"]});
})();
