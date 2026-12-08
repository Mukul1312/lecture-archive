/* Lines joining words where the two texts' order differs (plan 2j, Step 4, slice 6).

   A pair of stops flagged as two readings of one moment shows a word both answers keep twice,
   once in each stop. A thin red line joins the two copies, so the reader sees where each reading
   put it. `views.text_runs` names each line on both its words (data-join); a line is drawn only
   when both its words are on the page.

   The standard way to draw connectors over flowing text: one SVG laid over the text, each line
   placed from its two words' getBoundingClientRect, and drawn again when the text changes
   (MutationObserver) or its width does (ResizeObserver: the stop panel narrows the page). The
   SVG sits beside the text, not inside it, because Dash rebuilds the text's children; it takes
   no clicks, so every word stays clickable.

   On one line the curve rises into the space between lines; across a line break it runs from
   the lower edge of the first word to the upper edge of the second. Served from this machine; it
   fetches nothing. */
(function () {
  "use strict";

  var SVG = "http://www.w3.org/2000/svg";
  // The control points' height above a word; the curve peaks at 3/4 of it. Measured in Chrome:
  // the space between one line's boxes and the next is 6.8 px, so a peak of 4.5 px stays clear of
  // the box above (8 touched it).
  var RISE = 6;
  var text = null;
  var frame = 0;

  function draw() {
    frame = 0;
    var layer = document.getElementById("lecture-joins");
    if (!text || !layer || !text.isConnected) {
      return;
    }
    var ends = {};
    text.querySelectorAll("[data-join]").forEach(function (word) {
      word.dataset.join.split(" ").forEach(function (line) {
        (ends[line] = ends[line] || []).push(word);
      });
    });
    var origin = layer.getBoundingClientRect();
    var svg = document.createElementNS(SVG, "svg");
    svg.setAttribute("class", "joins");
    svg.setAttribute("aria-hidden", "true");
    Object.keys(ends).forEach(function (line) {
      if (ends[line].length !== 2) {
        return;
      }
      var box = ends[line].map(function (word) {
        var r = word.getBoundingClientRect();
        return {x: r.left + r.width / 2 - origin.left, top: r.top - origin.top,
                bottom: r.bottom - origin.top};
      }).sort(function (a, b) { return a.top - b.top || a.x - b.x; });
      var a = box[0], b = box[1], d;
      if (Math.abs(a.top - b.top) < 4) {
        d = "M" + a.x + "," + (a.top - 2) + " C" + a.x + "," + (a.top - 2 - RISE) + " " +
            b.x + "," + (b.top - 2 - RISE) + " " + b.x + "," + (b.top - 2);
      } else {
        d = "M" + a.x + "," + (a.bottom + 2) + " C" + a.x + "," + (a.bottom + 2 + RISE) + " " +
            b.x + "," + (b.top - 2 - RISE) + " " + b.x + "," + (b.top - 2);
      }
      var path = document.createElementNS(SVG, "path");
      path.setAttribute("d", d);
      path.setAttribute("data-line", line);
      svg.appendChild(path);
    });
    layer.replaceChildren(svg);
  }

  function soon() {
    if (!frame) {
      frame = requestAnimationFrame(draw);
    }
  }

  var changed = new MutationObserver(soon);
  var resized = new ResizeObserver(soon);

  // The text is made by Dash and can be replaced by another page; find it whenever the page
  // changes, and watch only it after that.
  function find() {
    var found = document.getElementById("lecture-text");
    if (found === text) {
      return;
    }
    changed.disconnect();
    resized.disconnect();
    text = found;
    if (text) {
      changed.observe(text, {childList: true, subtree: true, characterData: true});
      resized.observe(text);
      soon();
    }
  }

  new MutationObserver(find).observe(document.documentElement, {childList: true, subtree: true});
  window.addEventListener("resize", soon);
  find();
})();
