// The example call in Talk with Plofje. It plays by itself while it is on the screen, without sound.
// Unmute plays the recording from the start; from then on the recording keeps the time.
// The moving face is a copy of TalkingCoach in the app, for Plofje only.
(function () {
  var root = document.querySelector('.tk');
  if (!root) return;
  var one = function (s) { return root.querySelector(s); };
  var all = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var box = one('.tk-captions');
  var lines = all('.tk-lines p');
  var turns = all('.tk-bubble').map(function (el, i) {
    return {
      el: el, line: lines[i], words: Array.prototype.slice.call(el.children), plofje: el.classList.contains('is-plofje'),
      start: +el.dataset.start, end: +el.dataset.end, at: el.dataset.at.split(' ').map(Number),
      level: el.dataset.level || '', happy: el.dataset.happy ? +el.dataset.happy : null, en: el.dataset.en
    };
  });
  var LENGTH = turns[turns.length - 1].end + 1;
  var CALL = 300; // a call in the app takes 5 minutes
  var END_SECONDS = 7;

  var audio = new Audio();
  audio.preload = 'none';
  audio.src = root.dataset.audio;

  var time = 0;
  var sound = false;
  var heard = false;
  var paused = calm; // less motion: it starts when the visitor presses play
  var micOff = false;
  var ended = false;
  var hungUp = false;
  var endedFor = 0;
  var subtitles = true;
  var onScreen = false;
  var fresh = calm; // a still picture of the whole talk, until play

  function running() { return onScreen && !document.hidden && !paused && !micOff && !ended; }

  /** Starts or stops the recording, so it always matches the picture. */
  function syncAudio() {
    if (!sound || !running()) { audio.pause(); return; }
    if (!audio.paused) return;
    if (Math.abs(audio.currentTime - time) > 0.15) audio.currentTime = time;
    var started = audio.play();
    if (started) started.catch(function (error) {
      if (error.name === 'AbortError') return; // paused again before it began
      sound = false;
      update();
    });
  }
  audio.addEventListener('error', function () { sound = false; update(); });

  /** Everything that changes with a tap. */
  function update() {
    var stopped = paused || micOff || ended;
    root.classList.toggle('is-sound', sound);
    root.classList.toggle('is-paused', stopped);
    root.classList.toggle('is-mic-off', micOff);
    root.classList.toggle('no-subs', !subtitles);
    one('[data-tk=play]').setAttribute('aria-label', stopped ? 'Play the example' : 'Pause the example');
    one('[data-tk=mic]').setAttribute('aria-pressed', micOff ? 'true' : 'false');
    one('[data-tk=subtitles]').textContent = subtitles ? 'Hide subtitles' : 'Show subtitles';
    one('.tk-end').hidden = !ended;
    one('.tk-call').inert = ended || !one('.tk-sheet').hidden;
    syncAudio();
    show();
  }

  function put(el, text) { if (el.textContent !== text) el.textContent = text; }

  /** The call as it looks at `time`. */
  function show() {
    var now = fresh ? LENGTH : time;
    var last = null;
    var talking = null;
    turns.forEach(function (turn) {
      var begun = now >= turn.start;
      if (turn.el.hidden === begun) {
        turn.el.hidden = !begun;
        turn.line.hidden = !begun;
      }
      if (!begun) return;
      last = turn;
      if (now < turn.end) talking = turn;
      turn.words.forEach(function (word, i) { word.style.opacity = now >= turn.at[i] ? '' : '0'; });
    });
    if (show.last !== last) {
      show.last = last;
      box.scrollTop = box.scrollHeight;
      put(one('.tk-en p'), last ? last.en : 'Plofje starts the talk…');
    }
    var plofje = !!talking && talking.plofje && !micOff;
    root.classList.toggle('is-talking', plofje);
    root.classList.toggle('is-listening', !plofje);
    put(one('.tk-status'), micOff ? 'Ik hoor je niet' : plofje ? 'Plofje praat…' : talking ? 'Ik luister…' : 'Plofje luistert…');
    var left = Math.round(CALL - Math.min(now, LENGTH));
    put(one('.tk-time'), Math.floor(left / 60) + ':' + ('0' + left % 60).slice(-2));
    one('.tk-ring-fill').setAttribute('stroke-dashoffset', (100 * left / CALL).toFixed(1));
    return talking;
  }

  function restart() {
    time = 0;
    ended = hungUp = paused = micOff = fresh = false;
    endedFor = 0;
    audio.pause();
    update();
  }

  function finish(byHand) {
    ended = true;
    hungUp = byHand;
    endedFor = 0;
    one('.tk-sheet').hidden = true;
    update();
  }

  function sheet(open) {
    one('.tk-sheet').hidden = !open;
    update();
    one(open ? '[data-tk=close]' : '[data-tk=transcript]').focus({ preventScroll: true });
  }

  var taps = {
    sound: function () {
      sound = !sound;
      // The first time with sound: the whole talk, from the start.
      if (sound && (!heard || ended)) { heard = true; restart(); return; }
      if (sound) { paused = micOff = false; }
      update();
    },
    play: function () {
      if (ended || fresh) return restart();
      var stopped = paused || micOff;
      paused = !stopped;
      micOff = false;
      update();
    },
    mic: function () {
      if (fresh) return restart();
      micOff = !micOff;
      paused = false;
      update();
    },
    subtitles: function () { subtitles = !subtitles; update(); box.scrollTop = box.scrollHeight; },
    transcript: function () { sheet(true); },
    close: function () { sheet(false); },
    hangup: function () { finish(true); one('[data-tk=replay]').focus({ preventScroll: true }); },
    replay: function () { restart(); one('[data-tk=play]').focus({ preventScroll: true }); }
  };
  root.addEventListener('click', function (e) {
    var button = e.target.closest('[data-tk]');
    if (button) taps[button.dataset.tk]();
    else if (e.target === one('.tk-sheet')) sheet(false);
  });
  root.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !one('.tk-sheet').hidden) sheet(false);
  });

  // ── The face ──────────────────────────────────────────────────────────────
  var LIP = [[232.5, 210, 243, 220, 258, 210.5, 273, 218.5, 284, 206.5], [229, 205, 243, 223, 258, 210.5, 274, 222, 288, 201.5]];
  var EDGE = [[237.5, 213.5, 246, 217, 258, 210.5, 271, 217, 280, 211], [235, 210.5, 246, 219, 258, 210.5, 272, 218, 283, 207]];
  var DROP = 27;
  var EYES = [[197.5, 171], [313, 162]];
  var BROWS = [[196, 138], [311, 129]];
  var RX = 17, RY = 21;
  var parts = { lip: one('.tk-lip'), jaw: one('.tk-jaw'), clip: one('.tk-clip'), tongue: one('.tk-tongue'), body: one('.tk-body'), brows: one('.tk-brows'), lids: all('.tk-lids') };
  var open = 0, tilt = 0, happy = 0, nextBlink = performance.now() + 1200;

  function mix(pair) { return pair[0].map(function (n, i) { return n + (pair[1][i] - n) * happy; }); }
  function curve(p) { return 'M' + p[0] + ' ' + p[1] + ' Q' + p[2] + ' ' + p[3] + ' ' + p[4] + ' ' + p[5] + ' Q' + p[6] + ' ' + p[7] + ' ' + p[8] + ' ' + p[9]; }

  function blinkAt(ms) {
    if (ms < 0) return 0;
    if (ms < 80) return ms / 80;
    return ms < 130 ? 1 : Math.max(0, 1 - (ms - 130) / 150);
  }

  function face(now, passed, talking) {
    var live = running();
    var level = live && talking && talking.plofje ? (+talking.level[Math.floor((time - talking.start) * 20)] || 0) / 9 : 0;
    var target = Math.pow(level, 1.3);
    open += (target - open) * (1 - Math.exp(-passed / (target > open ? 30 : 40)));
    if (open < 0.03 && target === 0) open = 0;
    var glad = !fresh && turns.some(function (t) { return t.happy !== null && time >= t.happy && time < t.happy + 4; });
    happy += ((glad ? 1 : 0) - happy) * (1 - Math.exp(-passed / 220));

    var edge = mix(EDGE);
    var dx = edge[8] - edge[0], dy = edge[9] - edge[1], size = Math.hypot(dx, dy), depth = DROP * open / 0.75;
    var downX = -dy / size * depth, downY = dx / size * depth;
    var jaw = curve(edge) + ' C' + (edge[8] - dx * 0.08 + downX) + ' ' + (edge[9] - dy * 0.08 + downY) + ' ' +
      (edge[0] + dx * 0.08 + downX) + ' ' + (edge[1] + dy * 0.08 + downY) + ' ' + edge[0] + ' ' + edge[1] + ' Z';
    parts.lip.setAttribute('d', curve(mix(LIP)));
    parts.jaw.setAttribute('d', jaw);
    parts.clip.setAttribute('d', jaw);
    parts.jaw.setAttribute('opacity', open < 0.04 ? 0 : 1);
    parts.tongue.setAttribute('opacity', open < 0.04 ? 0 : 1);
    parts.tongue.setAttribute('cy', (edge[9] + edge[1]) / 2 + DROP * (0.55 + open * 0.5));

    if (now > nextBlink + 280) nextBlink = now + (Math.random() < 0.15 ? 120 : 1800 + Math.random() * 2500);
    var closed = Math.max(blinkAt(now - nextBlink), happy), wide = 1 - closed;
    var corner = 0.3 * happy * closed, middle = (0.75 - 1.65 * happy) * closed, low = 1.2 * wide - 0.08 * closed;
    EYES.forEach(function (eye, i) {
      var y = function (n) { return eye[1] + RY * n; };
      var l = eye[0] - RX * 1.05, r = eye[0] + RX * 1.05, lids = parts.lids[i].children;
      lids[0].setAttribute('d', 'M' + l + ' ' + y(corner - 1.2 * wide) + ' Q' + eye[0] + ' ' + y(middle - 1.2 * wide) + ' ' + r + ' ' + y(corner - 1.2 * wide) + ' V' + y(-2) + ' H' + l + ' Z');
      lids[1].setAttribute('d', 'M' + l + ' ' + y(low + corner) + ' Q' + eye[0] + ' ' + y(low + middle) + ' ' + r + ' ' + y(low + corner) + ' V' + y(2) + ' H' + l + ' Z');
      lids[2].setAttribute('d', 'M' + (eye[0] - RX * 0.75) + ' ' + y(corner) + ' Q' + eye[0] + ' ' + y(middle) + ' ' + (eye[0] + RX * 0.75) + ' ' + y(corner));
      lids[2].setAttribute('opacity', closed > 0.6 ? 1 : 0);
      var b = BROWS[i];
      parts.brows.children[i].setAttribute('d', 'M' + (b[0] - 13) + ' ' + (b[1] - happy) + ' Q' + b[0] + ' ' + (b[1] - 7 * happy) + ' ' + (b[0] + 13) + ' ' + (b[1] - happy));
    });
    parts.brows.setAttribute('opacity', Math.min(1, happy * 1.5));

    if (!calm) {
      tilt += ((live && talking && !talking.plofje ? 5 : 0) - tilt) * (1 - Math.exp(-passed / 220));
      var sway = paused || micOff ? 0 : Math.sin(now / 1100) * 0.8;
      var bounce = live ? happy * Math.abs(Math.sin(now / 320)) * 3 : 0;
      parts.body.setAttribute('transform', 'translate(0 ' + (-open * 4 - bounce) + ') rotate(' + (tilt + sway) + ' 256 372)');
    }
  }

  // ── The clock ─────────────────────────────────────────────────────────────
  var before = 0;
  var frame = 0;
  function tick(now) {
    var passed = Math.min(64, now - before);
    before = now;
    if (running()) {
      if (sound) {
        // The recording waits while it loads, and the picture waits with it.
        time = audio.ended ? time + passed / 1000 : Math.max(0, audio.currentTime);
      } else {
        time += passed / 1000;
      }
      if (time >= LENGTH) finish(false);
    } else if (ended && !hungUp && !sound) {
      // Without sound it starts again by itself; with sound once is enough.
      endedFor += passed / 1000;
      if (endedFor > END_SECONDS && !one('.tk-end').contains(document.activeElement)) restart();
    }
    face(now, passed, show());
    frame = requestAnimationFrame(tick);
  }

  one('.tk-bar').hidden = false;
  document.addEventListener('visibilitychange', syncAudio);
  new IntersectionObserver(function (entries) {
    onScreen = entries[entries.length - 1].isIntersecting;
    cancelAnimationFrame(frame);
    if (onScreen) { before = performance.now(); frame = requestAnimationFrame(tick); }
    syncAudio();
  }, { threshold: 0.3 }).observe(one('.tk-phone'));
  update();
})();
