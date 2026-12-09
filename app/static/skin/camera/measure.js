/*
 * FC-1 / FC-2: on-device face measurements. Pure functions only (no DOM, no
 * network), so node can unit-test them with synthetic images.
 *
 * The photo never leaves the phone: capture.js runs these functions on the
 * camera frame and sends ONLY the returned numbers to POST /api/v1/skin/camera/,
 * where skin/camera.py checks the ranges and turns them into bands.
 *
 * Keep QUALITY_LIMITS, MEASUREMENT_VERSION and MEASUREMENT_KEYS in step with
 * skin/camera.py (skin/tests/test_camera.py checks this).
 *
 * All thresholds are PROVISIONAL (FC-5 tunes them with beta users and a
 * dermatologist). Redness is harder to see on brown skin, which is why redness
 * is measured as a cheek-minus-forehead difference, not an absolute value.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.FaceMeasure = factory();
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var MEASUREMENT_VERSION = "fc2-2026-12";

  var MEASUREMENT_KEYS = [
    "tzone_shine_fraction", "tzone_l_mean", "tzone_a_mean",
    "cheek_l_mean", "cheek_a_mean", "cheek_l_std", "under_eye_l_mean"
  ];

  var QUALITY_LIMITS = {
    min_brightness: 70,
    max_brightness: 215,
    min_sharpness: 60,
    max_yaw: 15,
    max_pitch: 15,
    max_roll: 12,
    min_face_width_ratio: 0.30,
    max_face_width_ratio: 0.85
  };

  var QUALITY_MESSAGES = {
    too_dark: "The photo is too dark. Face a window or a bright light and try again.",
    too_bright: "The photo is too bright. Move out of direct sunlight or away from the lamp.",
    blurry: "The photo is blurry. Hold the phone still, or rest it on something, and try again.",
    angled: "Your face is turned or tilted. Look straight at the camera.",
    too_far: "Move the phone a little closer so your face fills the oval.",
    too_close: "Move the phone a little further away so your whole face fits in the oval."
  };

  // A pixel counts as shine (a specular highlight) when it is much lighter than
  // its own region and nearly colourless. The floor is low on purpose: on brown
  // skin (region L* around 35-60) highlights rarely reach the L* 75+ of lighter
  // skin, and an absolute floor there would under-report oiliness.
  var SHINE = { min_l: 55, delta_l: 15, max_chroma: 15 };

  // The whole face must be inside the frame, with this margin (fraction of the frame).
  var FRAME_MARGIN = 0.02;

  // MediaPipe Face Landmarker (478-point mesh) indices around each region. The
  // polygon is the convex hull of these points, so their order does not matter.
  var REGION_LANDMARKS = {
    forehead: [109, 10, 338, 337, 151, 108, 69, 299],
    nose: [168, 6, 197, 195, 5, 4, 45, 275, 122, 351],
    cheek_right: [116, 123, 147, 187, 205, 36, 101, 50],
    cheek_left: [345, 352, 376, 411, 425, 266, 330, 280],
    under_eye_right: [226, 31, 228, 229, 230, 231, 232, 111, 117, 118, 119, 120],
    under_eye_left: [446, 261, 448, 449, 450, 451, 452, 340, 346, 347, 348, 349]
  };

  // Face edges and pose points used when no transformation matrix is available.
  var POINTS = { faceLeft: 234, faceRight: 454, top: 10, chin: 152, noseTip: 1, eyeRight: 33, eyeLeft: 263 };

  // ---------------------------------------------------------------- colour --

  function srgbToLinear(c) {
    c = c / 255;
    return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  }

  function labF(t) {
    return t > 216 / 24389 ? Math.cbrt(t) : (24389 / 27 * t + 16) / 116;
  }

  /** sRGB (0-255) to CIELAB (D65): [L*, a*, b*]. */
  function rgbToLab(r, g, b) {
    var rl = srgbToLinear(r), gl = srgbToLinear(g), bl = srgbToLinear(b);
    var x = (0.4124564 * rl + 0.3575761 * gl + 0.1804375 * bl) / 0.95047;
    var y = 0.2126729 * rl + 0.7151522 * gl + 0.0721750 * bl;
    var z = (0.0193339 * rl + 0.1191920 * gl + 0.9503041 * bl) / 1.08883;
    var fx = labF(x), fy = labF(y), fz = labF(z);
    return [116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)];
  }

  /** Rec. 601 luma, 0-255. */
  function luma(r, g, b) {
    return 0.299 * r + 0.587 * g + 0.114 * b;
  }

  // -------------------------------------------------------------- geometry --

  function toPixels(landmarks, indices, width, height) {
    return indices.map(function (i) {
      var p = landmarks[i];
      return { x: p.x * width, y: p.y * height };
    });
  }

  /** Convex hull (monotone chain) of {x, y} points. */
  function convexHull(points) {
    var pts = points.slice().sort(function (p, q) { return p.x - q.x || p.y - q.y; });
    if (pts.length < 3) return pts;
    function cross(o, a, b) { return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x); }
    var lower = [], upper = [], i;
    for (i = 0; i < pts.length; i++) {
      while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], pts[i]) <= 0) lower.pop();
      lower.push(pts[i]);
    }
    for (i = pts.length - 1; i >= 0; i--) {
      while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], pts[i]) <= 0) upper.pop();
      upper.push(pts[i]);
    }
    upper.pop();
    lower.pop();
    return lower.concat(upper);
  }

  /** Even-odd point-in-polygon test. */
  function pointInPolygon(x, y, polygon) {
    var inside = false;
    for (var i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
      var a = polygon[i], b = polygon[j];
      if ((a.y > y) !== (b.y > y) && x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x) inside = !inside;
    }
    return inside;
  }

  /** Pixel polygons for every region, from normalised landmarks. */
  function regionPolygons(landmarks, width, height) {
    var out = {};
    Object.keys(REGION_LANDMARKS).forEach(function (name) {
      out[name] = convexHull(toPixels(landmarks, REGION_LANDMARKS[name], width, height));
    });
    return out;
  }

  /** Axis-aligned face box in pixels (clamped to the image). */
  function faceBox(landmarks, width, height) {
    var minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    landmarks.forEach(function (p) {
      minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x);
      minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y);
    });
    var x0 = Math.max(0, Math.floor(minX * width)), y0 = Math.max(0, Math.floor(minY * height));
    var x1 = Math.min(width, Math.ceil(maxX * width)), y1 = Math.min(height, Math.ceil(maxY * height));
    return { x: x0, y: y0, width: Math.max(0, x1 - x0), height: Math.max(0, y1 - y0) };
  }

  // --------------------------------------------------------------- quality --

  /** Mean luma (0-255) inside a box. */
  function meanBrightness(image, box) {
    var sum = 0, n = 0, d = image.data;
    for (var y = box.y; y < box.y + box.height; y++) {
      for (var x = box.x; x < box.x + box.width; x++) {
        var i = (y * image.width + x) * 4;
        sum += luma(d[i], d[i + 1], d[i + 2]);
        n++;
      }
    }
    return n ? sum / n : 0;
  }

  /** Sharpness: variance of the 4-neighbour Laplacian of luma inside a box. */
  function laplacianVariance(image, box) {
    var d = image.data, w = image.width;
    function L(x, y) { var i = (y * w + x) * 4; return luma(d[i], d[i + 1], d[i + 2]); }
    var sum = 0, sumSq = 0, n = 0;
    for (var y = Math.max(1, box.y); y < Math.min(image.height - 1, box.y + box.height); y++) {
      for (var x = Math.max(1, box.x); x < Math.min(w - 1, box.x + box.width); x++) {
        var v = L(x - 1, y) + L(x + 1, y) + L(x, y - 1) + L(x, y + 1) - 4 * L(x, y);
        sum += v; sumSq += v * v; n++;
      }
    }
    if (!n) return 0;
    var mean = sum / n;
    return Math.max(0, sumSq / n - mean * mean);
  }

  function degrees(rad) { return rad * 180 / Math.PI; }
  function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

  /** An angle folded into (-90, 90]: a model whose axes are flipped 180 degrees still reads as frontal. */
  function foldAngle(a) {
    if (a > 90) return a - 180;
    if (a <= -90) return a + 180;
    return a;
  }

  /** yaw/pitch/roll in degrees from MediaPipe's 4x4 column-major face transformation matrix. */
  function poseFromMatrix(m) {
    var r00 = m[0], r10 = m[1], r20 = m[2], r21 = m[6], r22 = m[10];
    return {
      yaw: degrees(Math.atan2(-r20, Math.sqrt(r21 * r21 + r22 * r22))),
      pitch: foldAngle(degrees(Math.atan2(r21, r22))),
      roll: foldAngle(degrees(Math.atan2(r10, r00)))
    };
  }

  /**
   * Rough yaw/pitch/roll in degrees from landmarks (fallback when there is no
   * matrix). `aspect` is frame width / height, so roll is measured in pixels.
   */
  function poseFromLandmarks(landmarks, aspect) {
    aspect = aspect || 1;
    var l = landmarks[POINTS.faceLeft], r = landmarks[POINTS.faceRight];
    var top = landmarks[POINTS.top], chin = landmarks[POINTS.chin], nose = landmarks[POINTS.noseTip];
    var er = landmarks[POINTS.eyeRight], el = landmarks[POINTS.eyeLeft];
    var across = (nose.x - l.x) / ((r.x - l.x) || 1e-6);
    var down = (nose.y - top.y) / ((chin.y - top.y) || 1e-6);
    return {
      yaw: degrees(Math.asin(clamp(2 * across - 1, -1, 1))),
      pitch: degrees(Math.asin(clamp((down - 0.58) * 2.5, -1, 1))),
      roll: degrees(Math.atan2(el.y - er.y, (el.x - er.x) * aspect))
    };
  }

  /** True when every landmark is inside the frame with FRAME_MARGIN to spare. */
  function faceInFrame(landmarks) {
    var lo = FRAME_MARGIN, hi = 1 - FRAME_MARGIN;
    return landmarks.every(function (p) { return p.x >= lo && p.x <= hi && p.y >= lo && p.y <= hi; });
  }

  function faceWidthRatio(landmarks) {
    return clamp(Math.abs(landmarks[POINTS.faceRight].x - landmarks[POINTS.faceLeft].x), 0, 1);
  }

  /** The FC-1 quality gate. Same rules and order as skin/camera.py quality_problems. */
  function qualityProblems(q) {
    var lim = QUALITY_LIMITS, problems = [];
    if (q.brightness < lim.min_brightness) problems.push("too_dark");
    else if (q.brightness > lim.max_brightness) problems.push("too_bright");
    if (q.sharpness < lim.min_sharpness) problems.push("blurry");
    if (Math.abs(q.yaw) > lim.max_yaw || Math.abs(q.pitch) > lim.max_pitch || Math.abs(q.roll) > lim.max_roll) problems.push("angled");
    if (q.face_width_ratio < lim.min_face_width_ratio) problems.push("too_far");
    else if (q.face_width_ratio > lim.max_face_width_ratio) problems.push("too_close");
    return problems;
  }

  /** Quality numbers for a frame: brightness, sharpness, pose and face size. */
  function measureQuality(image, landmarks, matrix) {
    var box = faceBox(landmarks, image.width, image.height);
    var pose = matrix ? poseFromMatrix(matrix) : poseFromLandmarks(landmarks, image.width / image.height);
    return {
      brightness: clamp(meanBrightness(image, box), 0, 255),
      sharpness: clamp(laplacianVariance(image, box), 0, 100000),
      yaw: clamp(pose.yaw, -90, 90),
      pitch: clamp(pose.pitch, -90, 90),
      roll: clamp(pose.roll, -90, 90),
      face_width_ratio: faceWidthRatio(landmarks)
    };
  }

  // ---------------------------------------------------------- measurements --

  /**
   * Colour statistics over the pixels inside one or more polygons:
   * {count, l_mean, a_mean, l_std, shine_fraction}. `step` samples every n-th pixel.
   */
  function regionStats(image, polygons, step) {
    step = step || 1;
    var d = image.data, labs = [];
    polygons.forEach(function (poly) {
      if (!poly || poly.length < 3) return;
      var minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
      poly.forEach(function (p) {
        minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x);
        minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y);
      });
      for (var y = Math.max(0, Math.floor(minY)); y < Math.min(image.height, Math.ceil(maxY)); y += step) {
        for (var x = Math.max(0, Math.floor(minX)); x < Math.min(image.width, Math.ceil(maxX)); x += step) {
          if (!pointInPolygon(x + 0.5, y + 0.5, poly)) continue;
          var i = (y * image.width + x) * 4;
          labs.push(rgbToLab(d[i], d[i + 1], d[i + 2]));
        }
      }
    });
    var n = labs.length;
    if (!n) return { count: 0, l_mean: 0, a_mean: 0, l_std: 0, shine_fraction: 0 };
    var sumL = 0, sumA = 0;
    labs.forEach(function (lab) { sumL += lab[0]; sumA += lab[1]; });
    var lMean = sumL / n, aMean = sumA / n, varL = 0, shine = 0;
    var shineL = Math.max(SHINE.min_l, lMean + SHINE.delta_l);
    labs.forEach(function (lab) {
      varL += (lab[0] - lMean) * (lab[0] - lMean);
      if (lab[0] >= shineL && Math.sqrt(lab[1] * lab[1] + lab[2] * lab[2]) <= SHINE.max_chroma) shine++;
    });
    return { count: n, l_mean: lMean, a_mean: aMean, l_std: Math.sqrt(varL / n), shine_fraction: shine / n };
  }

  function round(v, places) {
    var f = Math.pow(10, places);
    return Math.round(v * f) / f;
  }

  /**
   * FC-2: the numbers sent to the server. `polygons` comes from regionPolygons.
   * Returns null when a region has no pixels (face partly out of frame).
   */
  function measureFace(image, polygons, step) {
    var tzone = regionStats(image, [polygons.forehead, polygons.nose], step);
    var cheeks = regionStats(image, [polygons.cheek_right, polygons.cheek_left], step);
    var underEye = regionStats(image, [polygons.under_eye_right, polygons.under_eye_left], step);
    if (!tzone.count || !cheeks.count || !underEye.count) return null;
    return {
      tzone_shine_fraction: round(tzone.shine_fraction, 4),
      tzone_l_mean: round(tzone.l_mean, 2),
      tzone_a_mean: round(clamp(tzone.a_mean, -20, 60), 2),
      cheek_l_mean: round(cheeks.l_mean, 2),
      cheek_a_mean: round(clamp(cheeks.a_mean, -20, 60), 2),
      cheek_l_std: round(clamp(cheeks.l_std, 0, 50), 2),
      under_eye_l_mean: round(underEye.l_mean, 2)
    };
  }

  /** The request body for POST /api/v1/skin/camera/. */
  function buildPayload(measurements, quality) {
    var q = {};
    Object.keys(quality).forEach(function (k) { q[k] = round(quality[k], 3); });
    return { version: MEASUREMENT_VERSION, measurements: measurements, quality: q };
  }

  return {
    MEASUREMENT_VERSION: MEASUREMENT_VERSION,
    MEASUREMENT_KEYS: MEASUREMENT_KEYS,
    QUALITY_LIMITS: QUALITY_LIMITS,
    QUALITY_MESSAGES: QUALITY_MESSAGES,
    REGION_LANDMARKS: REGION_LANDMARKS,
    SHINE: SHINE,
    rgbToLab: rgbToLab,
    luma: luma,
    convexHull: convexHull,
    pointInPolygon: pointInPolygon,
    regionPolygons: regionPolygons,
    faceBox: faceBox,
    meanBrightness: meanBrightness,
    laplacianVariance: laplacianVariance,
    poseFromMatrix: poseFromMatrix,
    poseFromLandmarks: poseFromLandmarks,
    faceWidthRatio: faceWidthRatio,
    faceInFrame: faceInFrame,
    qualityProblems: qualityProblems,
    measureQuality: measureQuality,
    regionStats: regionStats,
    measureFace: measureFace,
    buildPayload: buildPayload
  };
});
