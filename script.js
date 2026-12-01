(function () {
  // ---------------- USTAWIENIA ----------------
  var TEXT = "I LOVE YOU";
  var FLY_DURATION = 1.9;   // ile sekund leci jeden napis
  var MAX_DELAY = 3.5;      // w ciągu ilu sekund startują wszystkie napisy
  var WORD_COLORS = [
    [255, 77, 109],
    [255, 117, 143],
    [255, 143, 163],
    [255, 179, 193],
    [255, 235, 240]
  ];

  var canvas = document.getElementById("scene");
  var ctx = canvas.getContext("2d");

  var width = 0;
  var height = 0;
  var scale = 1;
  var center = { x: 0, y: 0 };
  var fontSize = 9;
  var words = [];
  var floaters = [];
  var startTime = performance.now();

  // ---------------- FUNKCJE POMOCNICZE ----------------
  function ease(t) {
    return 1 - Math.pow(1 - t, 3);
  }

  // Sprawdza, czy punkt ekranu leży wewnątrz serca
  function insideHeart(px, py) {
    var x = (px - center.x) / scale;
    var y = (center.y - py) / scale;
    return Math.pow(x * x + y * y - 1, 3) - x * x * Math.pow(y, 3) <= 0;
  }

  // Losowy punkt startu poza ekranem
  function randomStart() {
    var side = Math.floor(Math.random() * 4);
    if (side === 0) return { x: Math.random() * width, y: -40 };
    if (side === 1) return { x: Math.random() * width, y: height + 40 };
    if (side === 2) return { x: -80, y: Math.random() * height };
    return { x: width + 80, y: Math.random() * height };
  }

  // ---------------- BUDOWANIE SERCA Z NAPISÓW ----------------
  function buildWords() {
    words = [];
    ctx.font = "bold " + fontSize + "px Arial, sans-serif";

    var textWidth = ctx.measureText(TEXT).width;
    var rowHeight = fontSize * 1.9;
    var gap = fontSize * 0.9;
    var top = center.y - scale * 1.3;
    var bottom = center.y + scale * 1.05;

    for (var rowY = top; rowY < bottom; rowY += rowHeight) {
      var segments = [];
      var segStart = null;

      // Znajdź odcinki wiersza leżące wewnątrz serca
      for (var px = 0; px < width; px += 2) {
        var inside = insideHeart(px, rowY);
        if (inside && segStart === null) {
          segStart = px;
        } else if (!inside && segStart !== null) {
          segments.push([segStart, px]);
          segStart = null;
        }
      }

      segments.forEach(function (seg) {
        var usable = (seg[1] - seg[0]) - textWidth;
        if (usable < 0) return;

        var count = Math.floor(usable / (textWidth + gap)) + 1;
        var step = count > 1 ? usable / (count - 1) : 0;

        for (var i = 0; i < count; i++) {
          var x = count === 1
            ? (seg[0] + seg[1]) / 2
            : seg[0] + textWidth / 2 + step * i;

          words.push({
            target: { x: x, y: rowY },
            start: randomStart(),
            delay: Math.random() * MAX_DELAY,
            color: WORD_COLORS[Math.floor(Math.random() * WORD_COLORS.length)]
          });
        }
      });
    }
  }

  // ---------------- SERDUSZKA W TLE ----------------
  function buildFloaters() {
    floaters = [];
    for (var i = 0; i < 30; i++) {
      floaters.push({
        size: 10 + Math.random() * 16,
        speed: 0.4 + Math.random() * 0.9,
        sway: 10 + Math.random() * 20,
        phase: Math.random() * Math.PI * 2,
        x: Math.random() * width,
        y: Math.random() * height,
        alpha: 0.2 + Math.random() * 0.3
      });
    }
  }

  function drawFloaters(now) {
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";

    floaters.forEach(function (f) {
      f.y -= f.speed;
      if (f.y < -30) {
        f.y = height + 30;
        f.x = Math.random() * width;
      }

      var x = f.x + Math.sin(now / 1000 + f.phase) * f.sway;
      ctx.font = f.size + "px Arial, sans-serif";
      ctx.fillStyle = "rgba(255, 170, 200, " + f.alpha + ")";
      ctx.fillText("\u2665", x, f.y);
    });
  }

  // ---------------- RYSOWANIE NAPISÓW ----------------
  function drawWords(elapsed) {
    // Podwójne "dum-dum" bicie serca
    var beat = Math.pow(Math.max(0, Math.sin(elapsed * 2 * Math.PI * 1.1)), 6);
    var pulse = 1 + 0.035 * beat;

    ctx.font = "bold " + fontSize + "px Arial, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";

    words.forEach(function (w) {
      var progress = Math.min(1, Math.max(0, (elapsed - w.delay) / FLY_DURATION));
      if (progress === 0) return;

      var e = ease(progress);
      var x = w.start.x + (w.target.x - w.start.x) * e;
      var y = w.start.y + (w.target.y - w.start.y) * e;

      // Po złożeniu serce pulsuje względem środka
      if (progress >= 1) {
        x = center.x + (x - center.x) * pulse;
        y = center.y + (y - center.y) * pulse;
      }

      var alpha = Math.min(1, progress * 1.6);
      ctx.fillStyle = "rgba(" + w.color.join(",") + "," + alpha + ")";
      ctx.fillText(TEXT, x, y);
    });
  }

  // ---------------- ROZMIAR OKNA ----------------
  function resize() {
    var rect = canvas.getBoundingClientRect();
    var dpr = window.devicePixelRatio || 1;

    width = rect.width;
    height = rect.height;
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    scale = Math.min(width / 2.5, height / 2.6);
    center = { x: width / 2, y: height / 2 + scale * 0.125 };
    fontSize = Math.max(7, scale / 26.7);

    buildWords();
    buildFloaters();
    startTime = performance.now();
  }

  // ---------------- PĘTLA ANIMACJI ----------------
  function frame(now) {
    ctx.clearRect(0, 0, width, height);
    drawFloaters(now);
    drawWords((now - startTime) / 1000);
    requestAnimationFrame(frame);
  }

  var resizeTimer = null;
  window.addEventListener("resize", function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(resize, 150);
  });

  // Kliknięcie lub dotknięcie odtwarza animację od początku
  canvas.addEventListener("click", function () {
    buildWords();
    startTime = performance.now();
  });

  resize();
  requestAnimationFrame(frame);
})();
