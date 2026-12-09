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
  var MP_VERSION = "0.10.14";
  var MP_BUNDLE = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@" + MP_VERSION + "/vision_bundle.mjs";
  var MP_WASM = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@" + MP_VERSION + "/wasm";
  var MODEL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task";
  var PREVIEW_WIDTH = 320;   // live quality checks run on a small frame
  var MEASURE_WIDTH = 640;   // the measured frame

  var SIGNAL_LABELS = { oiliness: "Shine", redness: "Redness", dark_circles: "Under-eye darkness", uneven_tone: "Uneven tone" };
  var BAND_LABELS = { none: "not seen", mild: "a little", marked: "clearly" };

  var landmarker = null, mode = null, stream = null, timer = null, busy = false, done = false;
  var work = document.createElement("canvas");

  function $(id) { return document.getElementById(id); }
  function root() { return $("cameraStep"); }

  function hint(text, state) {
    var el = $("camHint");
    if (!el) return;
    el.textContent = text;
    el.dataset.state = state || "";
  }

  function grab(source, width) {
    var sw = source.videoWidth || source.width, sh = source.videoHeight || source.height;
    if (!sw || !sh) return null;
    var scale = Math.min(1, width / sw);
    work.width = Math.round(sw * scale);
    work.height = Math.round(sh * scale);
    var ctx = work.getContext("2d", { willReadFrequently: true });
    ctx.drawImage(source, 0, 0, work.width, work.height);
    return ctx.getImageData(0, 0, work.width, work.height);
  }

  function wipe() {
    // Leave no pixels behind once we are done with a frame or picture.
    work.getContext("2d").clearRect(0, 0, work.width, work.height);
    work.width = work.height = 1;
  }

  function loadLandmarker() {
    if (landmarker) return Promise.resolve(landmarker);
    return import(MP_BUNDLE).then(function (vision) {
      return vision.FilesetResolver.forVisionTasks(MP_WASM).then(function (fileset) {
        return vision.FaceLandmarker.createFromOptions(fileset, {
          baseOptions: { modelAssetPath: MODEL },
          runningMode: "VIDEO",
          numFaces: 1,
          outputFacialTransformationMatrixes: true
        });
      });
    }).then(function (lm) {
      landmarker = lm;
      mode = "VIDEO";
      return lm;
    });
  }

  function setMode(wanted) {
    if (mode === wanted) return Promise.resolve();
    mode = wanted;
    return landmarker.setOptions({ runningMode: wanted });
  }

  function firstFace(result) {
    if (!result || !result.faceLandmarks || !result.faceLandmarks.length) return null;
    var matrices = result.facialTransformationMatrixes || [];
    return { landmarks: result.faceLandmarks[0], matrix: matrices.length ? matrices[0].data : null };
  }

  function drawOverlay(ok) {
    var canvas = $("camOverlay");
    if (!canvas) return;
    var ctx = canvas.getContext("2d");
    canvas.width = canvas.clientWidth;
    canvas.height = canvas.clientHeight;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.lineWidth = 4;
    ctx.strokeStyle = ok ? "#3f7d58" : "#c98a2b";
    ctx.beginPath();
    ctx.ellipse(canvas.width / 2, canvas.height / 2, canvas.width * 0.28, canvas.height * 0.42, 0, 0, 2 * Math.PI);
    ctx.stroke();
  }

  function check(image, face) {
    var quality = M.measureQuality(image, face.landmarks, face.matrix);
    return { quality: quality, problems: M.qualityProblems(quality) };
  }

  function tick() {
    var video = $("camVideo");
    if (!landmarker || !video || video.readyState < 2 || busy || done) return;
    var face = firstFace(landmarker.detectForVideo(video, performance.now()));
    if (!face) {
      drawOverlay(false);
      hint("Put your whole face inside the oval.", "warn");
      $("camShoot").disabled = true;
      return;
    }
    var image = grab(video, PREVIEW_WIDTH);
    if (!image) return;
    var result = check(image, face);
    wipe();
    var ok = !result.problems.length;
    drawOverlay(ok);
    hint(ok ? "Looks good. Hold still and tap “Take photo”." : M.QUALITY_MESSAGES[result.problems[0]], ok ? "ok" : "warn");
    $("camShoot").disabled = !ok;
  }

  function csrfToken() {
    var input = document.querySelector("input[name=csrfmiddlewaretoken]");
    return input ? input.value : "";
  }

  function send(payload) {
    hint("Checking the numbers…", "");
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
        hint(reply.body.messages[0] || "Please try again.", "warn");
        return;
      }
      showResult(reply.body);
    }).catch(function () {
      hint("We couldn't check that photo. Please try again, or answer the questions instead.", "warn");
    });
  }

  function measureAndSend(image, face) {
    var result = check(image, face);
    if (result.problems.length) {
      hint(M.QUALITY_MESSAGES[result.problems[0]], "warn");
      return Promise.resolve();
    }
    var measurements = M.measureFace(image, M.regionPolygons(face.landmarks, image.width, image.height), 1);
    if (!measurements) {
      hint("Part of your face is out of the picture. Please try again.", "warn");
      return Promise.resolve();
    }
    return send(M.buildPayload(measurements, result.quality));
  }

  function showResult(body) {
    Object.keys(body.form_fields).forEach(function (name) {
      var input = document.querySelector('input[type=hidden][name="' + name + '"]');
      if (input) input.value = body.form_fields[name];
    });
    var list = $("camResult");
    list.innerHTML = "";
    Object.keys(SIGNAL_LABELS).forEach(function (key) {
      if (!body.signals[key]) return;
      var li = document.createElement("li");
      li.textContent = SIGNAL_LABELS[key] + ": " + BAND_LABELS[body.signals[key].band];
      list.appendChild(li);
    });
    $("camDone").style.display = "";
    done = true;
    hint("Done. Your photo was not sent or saved, only these readings.", "ok");
    stop();
  }

  function shoot() {
    var video = $("camVideo");
    if (busy || !landmarker || !video) return;
    busy = true;
    var face = firstFace(landmarker.detectForVideo(video, performance.now()));
    var image = face ? grab(video, MEASURE_WIDTH) : null;
    wipe();
    var pending = face && image ? measureAndSend(image, face) : Promise.resolve(hint("We couldn't find your face. Try again.", "warn"));
    pending.then(function () { busy = false; });
  }

  function upload(event) {
    var file = event.target.files && event.target.files[0];
    event.target.value = "";  // forget the file; it is never submitted
    if (!file || busy) return;
    busy = true;
    hint("Reading the photo on your phone…", "");
    var bitmap = null;
    loadLandmarker().then(function () {
      return createImageBitmap(file);
    }).then(function (bmp) {
      bitmap = bmp;
      return setMode("IMAGE");
    }).then(function () {
      var image = grab(bitmap, MEASURE_WIDTH);
      var face = image ? firstFace(landmarker.detect(work)) : null;
      wipe();
      if (bitmap.close) bitmap.close();
      if (!face) {
        hint("We couldn't find a face in that photo. Try one taken straight on, in good light.", "warn");
        return null;
      }
      return measureAndSend(image, face);
    }).catch(function () {
      hint("That photo couldn't be read. Try another one.", "warn");
    }).then(function () {
      busy = false;
      if (landmarker && !done) setMode("VIDEO");
    });
  }

  function unavailable() {
    hint("The camera check isn't available right now. Please answer the questions instead.", "warn");
    var alt = $("camSkip");
    if (alt) alt.classList.add("show");
  }

  function start() {
    if (done || stream || !root() || !M) return;
    hint("Loading the face check…", "");
    var canStream = navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.isSecureContext;
    var ready = loadLandmarker();
    if (!canStream) {
      ready.then(function () {
        hint("Live camera isn't available here. Upload a photo instead.", "warn");
      }, unavailable);
      return;
    }
    Promise.all([ready, navigator.mediaDevices.getUserMedia({ video: { facingMode: "user", width: { ideal: 1280 } }, audio: false })])
      .then(function (results) {
        stream = results[1];
        var video = $("camVideo");
        video.srcObject = stream;
        return video.play();
      })
      .then(function () { return setMode("VIDEO"); })
      .then(function () { timer = setInterval(tick, 250); })
      .catch(function (error) {
        if (!landmarker) return unavailable();
        hint(error && error.name === "NotAllowedError"
          ? "Camera permission was refused. You can upload a photo instead."
          : "The camera couldn't start. You can upload a photo instead.", "warn");
      });
  }

  function stop() {
    if (timer) clearInterval(timer);
    timer = null;
    if (stream) stream.getTracks().forEach(function (track) { track.stop(); });
    stream = null;
    var video = $("camVideo");
    if (video) video.srcObject = null;
    drawOverlay(done);
  }

  function hasResult() { return done; }

  document.addEventListener("DOMContentLoaded", function () {
    if (!root()) return;
    $("camShoot").addEventListener("click", shoot);
    $("camUpload").addEventListener("change", upload);
  });

  window.FaceCapture = { start: start, stop: stop, hasResult: hasResult };
})();
