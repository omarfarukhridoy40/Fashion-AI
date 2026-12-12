/*
 * FC-1: the camera check on the skin questionnaire.
 *
 * Runs MediaPipe Face Landmarker in the browser, guides the user (light,
 * distance, looking straight, no makeup), rejects dark / blurry / angled shots
 * with a clear message, and offers a photo upload as a fallback.
 *
 * PRIVACY: the photo never leaves the phone. Frames and uploaded pictures are
 * only drawn onto an in-memory canvas; measure.js turns them into a handful of
 * numbers and only those numbers are POSTed to /api/v1/skin/camera/. The
 * upload input has no name, so the form never submits the file either.
 */
(function () {
  "use strict";

  var M = window.FaceMeasure;
  // ARC-3: the page says where MediaPipe comes from (self-hosted under /static/vendor/
  // once fetched at build time, else the CDN); these are the CDN defaults.
  var MP_VERSION = "0.10.14";
  var CDN_BUNDLE = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@" + MP_VERSION + "/vision_bundle.mjs";
  var CDN_WASM = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@" + MP_VERSION + "/wasm";
  var CDN_MODEL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task";

  function assets() {
    var d = (root() && root().dataset) || {};
    return { bundle: d.mpBundle || CDN_BUNDLE, wasm: d.mpWasm || CDN_WASM, model: d.mpModel || CDN_MODEL };
  }
  // One frame width for the live check and the shot, so the sharpness limit means the same in both.
  var FRAME_WIDTH = 480;
  var MAX_UPLOAD_BYTES = 15 * 1024 * 1024;

  // I18N-1: text through Django's JavaScript catalogue (/jsi18n/), English when it isn't loaded.
  var _ = window.gettext || function (text) { return text; };
  var SIGNAL_LABELS = { oiliness: _("Shine"), redness: _("Redness"), dark_circles: _("Under-eye darkness"), uneven_tone: _("Uneven tone") };
  var BAND_LABELS = { none: _("not seen"), mild: _("a little"), marked: _("clearly") };
  var OUT_OF_FRAME = _("Move so your whole face is inside the oval.");

  var landmarkerPromise = null, landmarker = null, mode = null;
  var stream = null, timer = null, busy = false, done = false;
  var generation = 0;   // bumped by stop(): a start() still in flight then gives up
  var lastHint = "";
  var work = document.createElement("canvas");

  function $(id) { return document.getElementById(id); }
  function root() { return $("cameraStep"); }

  function hint(text, state) {
    var el = $("camHint");
    if (!el || text === lastHint) return;   // aria-live: announce changes only
    lastHint = text;
    el.textContent = text;
    el.dataset.state = state || "";
  }

  // HD-5: on a slow connection the face check (about 5 MB the first time) can take a while: say so, and offer a retry
  // when it fails to load instead of giving up.
  var SLOW_MS = 8000;
  var slowTimer = null;

  function watchSlow(mine) {
    clearTimeout(slowTimer);
    slowTimer = setTimeout(function () {
      if (mine === generation && !landmarker) hint(_("Still loading. This takes longer on a slow connection, please keep this page open."), "slow");
    }, SLOW_MS);
  }

  function showRetry(on) {
    var b = $("camRetry");
    if (b) b.hidden = !on;
  }

  function loadFailed() {
    clearTimeout(slowTimer);
    hint(_("The face check couldn't load. Check your internet connection and try again, or answer the questions instead."), "warn");
    showRetry(true);
  }

  function setShootEnabled(on) {
    var b = $("camShoot");
    if (b) b.disabled = !on;
  }

  function grab(source) {
    var sw = source.videoWidth || source.width, sh = source.videoHeight || source.height;
    if (!sw || !sh) return null;
    var scale = Math.min(1, FRAME_WIDTH / sw);
    var w = Math.round(sw * scale), h = Math.round(sh * scale);
    if (work.width !== w || work.height !== h) { work.width = w; work.height = h; }
    var ctx = work.getContext("2d", { willReadFrequently: true });
    ctx.drawImage(source, 0, 0, w, h);
    return ctx.getImageData(0, 0, w, h);
  }

  function wipe() {
    // Leave no pixels behind once we are done with a frame or picture.
    work.getContext("2d").clearRect(0, 0, work.width, work.height);
  }

  function loadLandmarker() {
    if (!landmarkerPromise) {
      var urls = assets();
      // HD-3: the model (about 3 MB) downloads at the same time as the bundle and the wasm, not after them.
      var modelBytes = fetch(urls.model).then(function (response) {
        if (!response.ok) throw new Error("model " + response.status);
        return response.arrayBuffer();
      }).then(function (buffer) { return new Uint8Array(buffer); });
      landmarkerPromise = Promise.all([import(urls.bundle), modelBytes]).then(function (loaded) {
        var vision = loaded[0], model = loaded[1];
        return vision.FilesetResolver.forVisionTasks(urls.wasm).then(function (fileset) {
          return vision.FaceLandmarker.createFromOptions(fileset, {
            baseOptions: { modelAssetBuffer: model },
            runningMode: "VIDEO",
            numFaces: 1,
            outputFacialTransformationMatrixes: true
          });
        });
      }).then(function (lm) {
        landmarker = lm;
        mode = "VIDEO";
        return lm;
      }, function (error) {
        landmarkerPromise = null;  // allow a retry later
        throw error;
      });
    }
    return landmarkerPromise;
  }

  function setMode(wanted) {
    if (mode === wanted) return Promise.resolve();
    mode = wanted;
    return Promise.resolve(landmarker.setOptions({ runningMode: wanted }));
  }

  function firstFace(result) {
    if (!result || !result.faceLandmarks || !result.faceLandmarks.length) return null;
    var matrices = result.facialTransformationMatrixes || [];
    return { landmarks: result.faceLandmarks[0], matrix: matrices.length ? matrices[0].data : null };
  }

  function drawOverlay(ok) {
    var canvas = $("camOverlay");
    if (!canvas) return;
    if (canvas.width !== canvas.clientWidth || canvas.height !== canvas.clientHeight) {
      canvas.width = canvas.clientWidth;
      canvas.height = canvas.clientHeight;
    }
    var ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.lineWidth = 4;
    ctx.strokeStyle = ok ? "#3f7d58" : "#c98a2b";
    ctx.beginPath();
    ctx.ellipse(canvas.width / 2, canvas.height / 2, canvas.width * 0.28, canvas.height * 0.42, 0, 0, 2 * Math.PI);
    ctx.stroke();
  }

  /** I18N-1 review: the quality hints in the user's language (same msgids as skin/camera.py), English if unknown. */
  function qualityText(code) {
    var text = {
      too_dark: _("The photo is too dark. Face a window or a bright light and try again."),
      too_bright: _("The photo is too bright. Move out of direct sunlight or away from the lamp."),
      blurry: _("The photo is blurry. Hold the phone still, or rest it on something, and try again."),
      angled: _("Your face is turned or tilted. Look straight at the camera."),
      too_far: _("Move the phone a little closer so your face fills the oval."),
      too_close: _("Move the phone a little further away so your whole face fits in the oval.")
    }[code];
    return text || M.QUALITY_MESSAGES[code];
  }

  /** {quality, problems, message} for one frame; message is null when the shot is usable. */
  function check(image, face) {
    var quality = M.measureQuality(image, face.landmarks, face.matrix);
    var problems = M.qualityProblems(quality);
    var message = problems.length ? qualityText(problems[0]) : (M.faceInFrame(face.landmarks) ? null : OUT_OF_FRAME);
    return { quality: quality, problems: problems, message: message };
  }

  function tick() {
    var video = $("camVideo");
    if (!landmarker || !stream || !video || video.readyState < 2 || busy || done) return;
    var face;
    try {
      face = firstFace(landmarker.detectForVideo(video, performance.now()));
    } catch (e) {
      return;
    }
    if (!face) {
      drawOverlay(false);
      hint(_("Put your whole face inside the oval."), "warn");
      setShootEnabled(false);
      return;
    }
    var image = grab(video);
    if (!image) return;
    var result = check(image, face);
    wipe();
    drawOverlay(!result.message);
    hint(result.message || _("Looks good. Hold still and tap “Take photo”."), result.message ? "warn" : "ok");
    setShootEnabled(!result.message);
  }

  function csrfToken() {
    var input = document.querySelector("input[name=csrfmiddlewaretoken]");
    return input ? input.value : "";
  }

  function send(payload) {
    hint(_("Checking the numbers…"), "");
    return fetch(root().dataset.endpoint, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
      body: JSON.stringify(payload)
    }).then(function (response) {
      return response.json().then(function (body) { return { ok: response.ok, body: body }; });
    }).then(function (reply) {
      if (!reply.ok) throw new Error("rejected");
      if (!reply.body.quality_ok) {
        hint(reply.body.messages[0] || _("Please try again."), "warn");
        return;
      }
      showResult(reply.body, payload);
    }).catch(function () {
      hint(_("We couldn't check that photo. Please try again, or answer the questions instead."), "warn");
    });
  }

  function measureAndSend(image, face) {
    var result = check(image, face);
    if (result.message) {
      hint(result.message, "warn");
      return Promise.resolve();
    }
    var measurements = M.measureFace(image, M.regionPolygons(face.landmarks, image.width, image.height), 1);
    if (!measurements) {
      hint(OUT_OF_FRAME, "warn");
      return Promise.resolve();
    }
    return send(M.buildPayload(measurements, result.quality));
  }

  function setCameraFields(fields) {
    document.querySelectorAll('input[type=hidden][name^="camera_"]').forEach(function (input) {
      input.value = fields[input.name] || "";
    });
  }

  function showResult(body, payload) {
    setCameraFields(body.form_fields);
    // DF-1: the same numbers ride along to the confirmed result, where they are kept only if the user agrees.
    var scan = document.querySelector('input[type=hidden][name="camera_scan"]');
    if (scan) scan.value = JSON.stringify(payload);
    var list = $("camResult");
    list.innerHTML = "";
    Object.keys(SIGNAL_LABELS).forEach(function (key) {
      if (!body.signals[key]) return;
      var li = document.createElement("li");
      var band = body.signals[key].band;
      li.textContent = _("%(signal)s: %(band)s").replace("%(signal)s", SIGNAL_LABELS[key]).replace("%(band)s", BAND_LABELS[band] || band);
      list.appendChild(li);
    });
    $("camDone").style.display = "";
    done = true;
    stop();
    hint(_("Done. Your photo was not sent or saved, only these readings."), "ok");
    $("camDone").focus();
  }

  function shoot() {
    var video = $("camVideo");
    if (busy || done || !landmarker || !stream || !video || video.readyState < 2) return;
    busy = true;
    var pending;
    try {
      var face = firstFace(landmarker.detectForVideo(video, performance.now()));
      var image = face ? grab(video) : null;
      wipe();
      if (face && image) {
        pending = measureAndSend(image, face);
      } else {
        hint(_("We couldn't find your face. Try again."), "warn");
        pending = Promise.resolve();
      }
    } catch (e) {
      hint(_("Something went wrong. Please try again."), "warn");
      pending = Promise.resolve();
    }
    pending.then(function () { busy = false; }, function () { busy = false; });
  }

  function upload(event) {
    var file = event.target.files && event.target.files[0];
    event.target.value = "";  // forget the file; it is never submitted
    if (!file || busy) return;
    if (file.size > MAX_UPLOAD_BYTES) {
      hint(_("That photo is too large. Please pick a smaller one."), "warn");
      return;
    }
    busy = true;
    hint(_("Reading the photo on your phone…"), "");
    var bitmap = null;
    loadLandmarker().then(null, function () {
      throw new Error("unavailable");
    }).then(function () {
      return createImageBitmap(file, { imageOrientation: "from-image" });
    }).then(function (bmp) {
      bitmap = bmp;
      return setMode("IMAGE");
    }).then(function () {
      var image = grab(bitmap);
      var face = image ? firstFace(landmarker.detect(work)) : null;
      wipe();
      if (bitmap.close) bitmap.close();
      if (!face) {
        hint(_("We couldn't find a face in that photo. Try one taken straight on, in good light."), "warn");
        return null;
      }
      return measureAndSend(image, face);
    }).catch(function (error) {
      if (error && error.message === "unavailable") unavailable();
      else hint(_("That photo couldn't be read. Try another one."), "warn");
    }).then(function () {
      return landmarker ? setMode("VIDEO") : null;
    }).catch(function () {
      // the next live start sets the mode again
    }).then(function () {
      busy = false;
    });
  }

  function unavailable() {
    hint(_("The camera check isn't available right now. Please answer the questions instead."), "warn");
  }

  function stopTracks(s) {
    if (s) s.getTracks().forEach(function (track) { track.stop(); });
  }

  function start() {
    if (done || stream || !root()) return;
    if (!M) { unavailable(); return; }
    var mine = ++generation;
    hint(_("Loading the face check…"), "");
    setShootEnabled(false);
    showRetry(false);
    watchSlow(mine);

    var canStream = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.isSecureContext);
    var modelReady = loadLandmarker();
    // HD-5: a fast failure (no network) can come before the camera opens and the handler below is attached; it is
    // reported there, so don't let it surface as an unhandled rejection meanwhile.
    modelReady.catch(function () {});

    if (!canStream) {
      modelReady.then(function () {
        clearTimeout(slowTimer);
        if (mine === generation) hint(_("Live camera isn't available here. Upload a photo instead."), "warn");
      }, function () {
        if (mine === generation) loadFailed();
      });
      return;
    }

    // The camera and the model start separately, so each failure gets its own message.
    navigator.mediaDevices.getUserMedia({ video: { facingMode: "user", width: { ideal: 1280 } }, audio: false })
      .then(function (s) {
        if (mine !== generation) { stopTracks(s); return null; }   // left the step meanwhile
        stream = s;
        var video = $("camVideo");
        video.srcObject = s;
        // HD-5 review M2: a model that failed to load is told apart from a video that wouldn't play.
        return video.play().then(function () {
          return modelReady.then(null, function () { throw { modelFailed: true }; });
        }).then(function () {
          clearTimeout(slowTimer);
          if (mine !== generation) return null;
          return setMode("VIDEO").then(function () {
            if (mine !== generation) return;
            if (timer) clearInterval(timer);
            timer = setInterval(tick, 250);
          });
        }, function (error) {
          if (mine !== generation) return;
          stop();
          if (error && error.modelFailed) loadFailed();
          else hint(_("The camera couldn't start. You can upload a photo instead."), "warn");
        });
      }, function (error) {
        if (mine !== generation) return;
        clearTimeout(slowTimer);      // HD-5 review M1: "still loading" must not replace this message later
        hint(error && error.name === "NotAllowedError"
          ? _("Camera permission was refused. You can upload a photo instead.")
          : _("The camera couldn't start. You can upload a photo instead."), "warn");
      });
  }

  function stop() {
    generation++;
    clearTimeout(slowTimer);
    if (timer) clearInterval(timer);
    timer = null;
    stopTracks(stream);
    stream = null;
    var video = $("camVideo");
    if (video) video.srcObject = null;
    setShootEnabled(false);
    drawOverlay(done);
  }

  /** Take the check again: forget the readings and restart the camera. */
  function retake() {
    done = false;
    setCameraFields({});
    $("camDone").style.display = "none";
    $("camResult").innerHTML = "";
    lastHint = "";
    start();
  }

  function hasResult() { return done; }

  document.addEventListener("DOMContentLoaded", function () {
    if (!root()) return;
    $("camShoot").addEventListener("click", shoot);
    $("camUpload").addEventListener("change", upload);
    var again = $("camRetake");
    if (again) again.addEventListener("click", retake);
    var retry = $("camRetry");
    if (retry) retry.addEventListener("click", function () { lastHint = ""; start(); });
  });
  // Never leave the camera on behind the user's back.
  window.addEventListener("pagehide", stop);
  document.addEventListener("visibilitychange", function () {
    if (document.hidden && stream) stop();
  });

  // send: the shoot and upload paths call it; the e2e flow calls it with fixed numbers (a fake camera shows no face).
  window.FaceCapture = { start: start, stop: stop, retake: retake, hasResult: hasResult, send: send };
})();
