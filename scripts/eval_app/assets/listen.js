/* The Lecture page's player and the text, kept together (plan 2j, Step 4, slice 5).

   What the player is saying is lit in the text and marked on the strip. Only the times the page
   was given are used, never guessed: each stop's run carries its stop's times and each word timed
   on its own carries its own (`views.text_runs`, as data-start and data-end). An element is lit
   while the playhead is inside its times, and for a breath after (up to BREATH seconds, or until
   the next timed element starts). After that the last one waits, shown as waiting, so it does not
   claim the voice is still there, until the next begins: the read-along page's rule, chosen by
   the steward on 12 October 2026. Stops overlap in time, so two runs can be lit at once.

   The text turns with the player: once the playhead leaves the stretch shown, it asks the page
   (through the `lecture-playhead` store) for the stretch that holds it, once per stretch. The
   other way round, a move of the stretch made by the reader (a drag, Earlier or Later, a dot,
   another lecture, a reload) that leaves the playhead outside sends the player to the stretch's
   start; a move the player asked for (`by` is "player") never does.

   The page keeps the lit words in view only while the reader can see them. Once they are out of
   sight (the reader scrolled away by wheel, bar or keyboard, or is working the strip above), the
   page stays where the reader put it, and "Follow the voice" brings the words back. The
   read-along page stops following on a wheel turn instead; here that would pull the page down
   from the strip and the switch whenever the voice moved on. Nothing scrolls on loading.
   Playing the lecture pauses a stop's clip in the panel, and the other way round.

   Served from this machine like the stylesheet; it fetches nothing. */
(function () {
  "use strict";

  var BREATH = 1.5;
  var view = null;          // the view the page shows: lecture, start, end, by
  var asked = false;        // whether the page was asked to follow, for this view
  var pendingSeek = null;   // where the player goes once its file is ready
  var watching = false;     // whether the reader could see the lit words, last time any were lit
  var scrolledByUs = 0;
  var items = [];           // the text's timed elements, by start
  var lit = [];
  var waiting = [];
  var indexedText = null;
  var dirty = true;
  var frame = 0;

  function $(id) {
    return document.getElementById(id);
  }

  function audio() {
    return $("lecture-audio");
  }

  function clock(seconds) {
    var s = Math.max(0, seconds);
    var h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
    var rest = (s % 60).toFixed(1).padStart(4, "0");
    return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + rest;
  }

  function fileIsTheLectures(player) {
    return !!(view && player && player.getAttribute("src") ===
              "/audio/" + view.lecture + ".mp3");
  }

  // One look on the next frame, when nothing is already looking every frame: for a page whose text
  // or strip arrives after the player is ready, which no media event would report.
  var soon = 0;

  function lookSoon() {
    if (!frame && !soon) {
      soon = requestAnimationFrame(function () {
        soon = 0;
        if (!frame) { tick(); }
      });
    }
  }

  // ---- the text's timed elements --------------------------------------------------------------
  // It watches the text and the times only, never the marks, so marking cannot set it off again.
  var watcher = new MutationObserver(function () { dirty = true; lookSoon(); });

  function index() {
    var text = $("lecture-text");
    if (text !== indexedText) {
      watcher.disconnect();
      if (text) {
        watcher.observe(text, {childList: true, subtree: true, characterData: true,
                               attributes: true, attributeFilter: ["data-start", "data-end"]});
      }
      indexedText = text;
      dirty = true;
    }
    if (!dirty || !text) {
      return;
    }
    dirty = false;
    // Dash may reuse an element for another word, so no old mark is left behind.
    text.querySelectorAll(".lt-now, .lt-wait").forEach(function (element) {
      element.classList.remove("lt-now", "lt-wait");
    });
    lit = [];
    waiting = [];
    items = Array.prototype.map.call(text.querySelectorAll("[data-start]"), function (element) {
      return {element: element, start: parseFloat(element.dataset.start),
              end: parseFloat(element.dataset.end)};
    }).sort(function (a, b) { return a.start - b.start || a.end - b.end; });
  }

  function mark(next, nextWaiting) {
    lit.forEach(function (item) {
      if (next.indexOf(item) < 0) { item.element.classList.remove("lt-now"); }
    });
    waiting.forEach(function (item) {
      if (nextWaiting.indexOf(item) < 0) { item.element.classList.remove("lt-wait"); }
    });
    var moved = next.some(function (item) { return lit.indexOf(item) < 0; });
    next.forEach(function (item) {
      if (lit.indexOf(item) < 0) { item.element.classList.add("lt-now"); }
    });
    nextWaiting.forEach(function (item) {
      if (waiting.indexOf(item) < 0) { item.element.classList.add("lt-wait"); }
    });
    lit = next;
    waiting = nextWaiting;
    if (moved && watching && lit.length) {
      keepInView(lit[0].element);
    }
  }

  // What is lit at time t: every element whose times hold it, else the last ones to end, for a
  // breath (lit) or until the next one starts (waiting).
  function light(t) {
    var holding = [], lastEnd = -Infinity, nextStart = Infinity;
    items.forEach(function (item) {
      if (item.start <= t && t < item.end) {
        holding.push(item);
      } else if (item.end <= t && item.end > lastEnd) {
        lastEnd = item.end;
      } else if (item.start > t && item.start < nextStart) {
        nextStart = item.start;
      }
    });
    if (holding.length) {
      mark(holding, []);
      return {now: holding};
    }
    var last = items.filter(function (item) { return item.end === lastEnd && item.start <= t; });
    if (!last.length) {
      mark([], []);
      return {now: []};
    }
    if (t < lastEnd + BREATH && t < nextStart) {
      mark(last, []);
      return {now: last};
    }
    mark([], last);
    return {now: [], waitingOn: last};
  }

  // A stop's run is named by its stop (Dash writes its id as JSON); a word outside every stop is
  // one nobody was asked about.
  function described(element) {
    var run = element.closest(".lt-stop");
    if (!run) {
      return "a word nobody was asked about";
    }
    try {
      return "#" + JSON.parse(run.id).key.split("/").pop();
    } catch (error) {
      return "a stop";
    }
  }

  function says(found) {
    var names = function (list) {
      var seen = [];
      list.forEach(function (item) {
        var name = described(item.element);
        if (seen.indexOf(name) < 0) { seen.push(name); }
      });
      return seen.join(", ");
    };
    if (found.now.length) {
      return names(found.now);
    }
    if (found.waitingOn) {
      return "after " + names(found.waitingOn) + "; no timed word yet";
    }
    return "no timed word here";
  }

  // ---- the playhead on the strip ----------------------------------------------------------------
  function playhead(t, ready) {
    var line = $("strip-playhead"), graph = $("tape-graph");
    watchStrip();
    if (!line) {
      return;
    }
    var plot = graph && graph.querySelector(".js-plotly-plot");
    var area = plot && plot.querySelector(".nsewdrag");
    var range = plot && plot.layout && plot.layout.xaxis && plot.layout.xaxis.range;
    if (!ready || !area || !range) {
      line.style.display = "none";
      return;
    }
    var box = area.getBoundingClientRect(), frameBox = line.parentElement.getBoundingClientRect();
    var share = (t / 60 - range[0]) / (range[1] - range[0]);
    if (!(share >= 0 && share <= 1)) {
      line.style.display = "none";
      return;
    }
    line.style.display = "block";
    line.style.left = (box.left - frameBox.left + share * box.width) + "px";
    line.style.top = (box.top - frameBox.top) + "px";
    line.style.height = box.height + "px";
  }

  // ---- one look at where the player is ----------------------------------------------------------
  function tick() {
    var player = audio();
    if (!player || !view) {
      return;
    }
    // Looked at before the text is indexed again, while the words lit last are still on the page.
    if (lit.length) {
      watching = lit.some(function (item) { return inView(item.element); }) || ourScroll();
    }
    index();
    var ready = fileIsTheLectures(player) && player.readyState >= 1;
    var t = player.currentTime;
    if (ready && pendingSeek === null && !asked && (t < view.start || t >= view.end) &&
        !(t >= view.end && view.end >= player.duration - 0.05)) {
      // The player has left the stretch: the text turns to where it is.
      asked = true;
      var set = window.dash_clientside && window.dash_clientside.set_props;
      if (set) {
        set("lecture-playhead", {data: {lecture: view.lecture, at: t}});
      }
    }
    var found = ready ? light(t) : (mark([], []), {now: []});
    var now = $("lecture-now");
    if (now) {
      now.textContent = ready ? clock(t) + " · " + says(found) : "";
    }
    playhead(t, ready);
    var button = $("lecture-follow");
    if (button && lit.length) {
      var out = !player.paused && !ourScroll() &&
                !lit.some(function (item) { return inView(item.element); });
      if (button.hidden === out) { button.hidden = !out; }
    } else if (button && player.paused && !button.hidden) {
      button.hidden = true;
    }
  }

  function loop() {
    tick();
    var player = audio();
    frame = player && !player.paused ? requestAnimationFrame(loop) : 0;
  }

  function seekPending() {
    var player = audio();
    if (pendingSeek === null || !fileIsTheLectures(player) || player.readyState < 1) {
      return;
    }
    player.currentTime = pendingSeek;
    pendingSeek = null;
  }

  // ---- keeping the lit words in view --------------------------------------------------------------
  // The text is seen below the player bar, which sticks under the page's header.
  function seenFrom() {
    var bar = $("lecture-audio-bar");
    return bar ? bar.getBoundingClientRect().bottom : 0;
  }

  function inView(element) {
    var box = element.getBoundingClientRect();
    return element.isConnected && box.bottom > seenFrom() && box.top < window.innerHeight;
  }

  // A smooth scroll of ours takes a moment, during which the words are on their way into view.
  function ourScroll() {
    return Date.now() - scrolledByUs < 900;
  }

  function keepInView(element) {
    var box = element.getBoundingClientRect();
    if (box.top < seenFrom() + 24 || box.bottom > window.innerHeight * 0.8) {
      scrolledByUs = Date.now();
      var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      element.scrollIntoView({block: "center", behavior: still ? "auto" : "smooth"});
    }
  }

  document.addEventListener("click", function (event) {
    if (event.target.closest && event.target.closest("#lecture-follow")) {
      event.target.closest("#lecture-follow").hidden = true;
      if (lit.length) {
        watching = true;
        keepInView(lit[0].element);
      }
    }
  });

  // ---- the player's own events (media events do not bubble, so they are caught on the way down) --
  document.addEventListener("play", function (event) {
    // One sound at a time: the lecture or a stop's clip.
    document.querySelectorAll("audio").forEach(function (other) {
      if (other !== event.target && !other.paused) { other.pause(); }
    });
    if (event.target === audio() && !frame) {
      frame = requestAnimationFrame(loop);
    }
  }, true);
  ["loadedmetadata", "seeked", "pause", "timeupdate"].forEach(function (name) {
    document.addEventListener(name, function (event) {
      if (event.target !== audio()) {
        return;
      }
      if (name === "loadedmetadata") {
        seekPending();
      }
      if (!frame) {
        tick();
      }
    }, true);
  });
  // The strip narrows beside an open stop panel and widens when it closes, and plotly draws it
  // again after the page sends it new figures: the playhead moves with it.
  var stripWatcher = new ResizeObserver(lookSoon);
  var watchedStrip = null;
  var watchedPlot = null;

  function watchStrip() {
    var line = $("strip-playhead");
    var strip = line && line.parentElement;
    if (strip !== watchedStrip) {
      stripWatcher.disconnect();
      if (strip) { stripWatcher.observe(strip); }
      watchedStrip = strip;
    }
    var plot = strip && strip.querySelector(".js-plotly-plot");
    if (plot && plot !== watchedPlot && typeof plot.on === "function") {
      plot.on("plotly_afterplot", lookSoon);
      watchedPlot = plot;
    }
  }

  // ---- what the page tells it ------------------------------------------------------------------
  window.lectureListen = {
    view: function (next) {
      if (!next) {
        return;
      }
      var player = audio();
      var lectureChanged = !view || view.lecture !== next.lecture;
      view = next;
      asked = false;
      if (next.by !== "player") {
        // A move by the reader: the player goes to the stretch's start if it is outside it.
        var t = lectureChanged || !player ? -1 : player.currentTime;
        if (t < next.start || t >= next.end) {
          pendingSeek = next.start;
        }
      }
      // The new file, when the lecture changed, is set by the page; it seeks once loaded.
      setTimeout(function () {
        seekPending();
        if (!frame) { tick(); }
      }, 0);
    }
  };
})();
