// FC-1 / FC-2: unit tests for static/skin/camera/measure.js. Synthetic images only
// (no photos of people). Run: node --test app/skin/tests/js/measure.test.js
"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const path = require("node:path");

const M = require(path.join(__dirname, "..", "..", "..", "static", "skin", "camera", "measure.js"));

function makeImage(width, height, colourAt) {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const [r, g, b] = colourAt(x, y);
      const i = (y * width + x) * 4;
      data[i] = r; data[i + 1] = g; data[i + 2] = b; data[i + 3] = 255;
    }
  }
  return { width, height, data };
}

function square(x0, y0, x1, y1) {
  return [{ x: x0, y: y0 }, { x: x1, y: y0 }, { x: x1, y: y1 }, { x: x0, y: y1 }];
}

const close = (actual, expected, tolerance, label) =>
  assert.ok(Math.abs(actual - expected) <= tolerance, `${label || ""} ${actual} not within ${tolerance} of ${expected}`);

test("rgbToLab matches reference values", () => {
  const white = M.rgbToLab(255, 255, 255);
  close(white[0], 100, 0.01, "white L"); close(white[1], 0, 0.01, "white a"); close(white[2], 0, 0.01, "white b");
  const black = M.rgbToLab(0, 0, 0);
  close(black[0], 0, 0.01, "black L");
  const red = M.rgbToLab(255, 0, 0);
  close(red[0], 53.24, 0.05, "red L"); close(red[1], 80.09, 0.05, "red a"); close(red[2], 67.20, 0.05, "red b");
  // A medium brown skin tone: positive a* (red) and b* (yellow).
  const brown = M.rgbToLab(141, 85, 36);
  assert.ok(brown[1] > 10 && brown[2] > 30);
});

test("luma", () => {
  close(M.luma(255, 255, 255), 255, 1e-9);
  close(M.luma(0, 0, 0), 0, 1e-9);
});

test("convex hull ignores order and inner points; point in polygon", () => {
  const hull = M.convexHull([{ x: 10, y: 10 }, { x: 0, y: 0 }, { x: 5, y: 5 }, { x: 10, y: 0 }, { x: 0, y: 10 }]);
  assert.equal(hull.length, 4);
  assert.ok(M.pointInPolygon(5, 5, hull));
  assert.ok(!M.pointInPolygon(11, 5, hull));
});

test("brightness of a uniform image", () => {
  const img = makeImage(20, 20, () => [128, 128, 128]);
  close(M.meanBrightness(img, { x: 0, y: 0, width: 20, height: 20 }), 128, 1e-9);
});

test("sharpness: flat is 0, fine detail is high, a soft gradient is low", () => {
  const box = { x: 0, y: 0, width: 40, height: 40 };
  assert.equal(M.laplacianVariance(makeImage(40, 40, () => [120, 100, 90]), box), 0);
  const checker = makeImage(40, 40, (x, y) => ((x + y) % 2 ? [200, 200, 200] : [60, 60, 60]));
  assert.ok(M.laplacianVariance(checker, box) > M.QUALITY_LIMITS.min_sharpness);
  const soft = makeImage(40, 40, (x) => [100 + x, 100 + x, 100 + x]);
  assert.ok(M.laplacianVariance(soft, box) < M.QUALITY_LIMITS.min_sharpness);
});

test("pose from the transformation matrix", () => {
  const identity = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
  const flat = M.poseFromMatrix(identity);
  close(flat.yaw, 0, 1e-9); close(flat.pitch, 0, 1e-9); close(flat.roll, 0, 1e-9);
  const t = 20 * Math.PI / 180;
  // Rotation about Y (column-major): r00=cos, r20=-sin, r02=sin, r22=cos.
  const yawed = [Math.cos(t), 0, -Math.sin(t), 0, 0, 1, 0, 0, Math.sin(t), 0, Math.cos(t), 0, 0, 0, 0, 1];
  close(M.poseFromMatrix(yawed).yaw, 20, 1e-6);
  // Rotation about Z: r00=cos, r10=sin.
  const rolled = [Math.cos(t), Math.sin(t), 0, 0, -Math.sin(t), Math.cos(t), 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
  close(M.poseFromMatrix(rolled).roll, 20, 1e-6);
});

function frontalLandmarks() {
  const lm = Array.from({ length: 478 }, () => ({ x: 0.5, y: 0.5 }));
  lm[234] = { x: 0.3, y: 0.5 };   // face left edge
  lm[454] = { x: 0.7, y: 0.5 };   // face right edge
  lm[10] = { x: 0.5, y: 0.2 };    // top of forehead
  lm[152] = { x: 0.5, y: 0.8 };   // chin
  lm[1] = { x: 0.5, y: 0.2 + 0.58 * 0.6 };  // nose tip
  lm[33] = { x: 0.4, y: 0.4 };    // eye corners
  lm[263] = { x: 0.6, y: 0.4 };
  return lm;
}

test("pose and face size from landmarks", () => {
  const lm = frontalLandmarks();
  const pose = M.poseFromLandmarks(lm);
  close(pose.yaw, 0, 1e-6); close(pose.pitch, 0, 1e-6); close(pose.roll, 0, 1e-6);
  close(M.faceWidthRatio(lm), 0.4, 1e-9);
  lm[1] = { x: 0.6, y: lm[1].y };  // nose far to one side: turned head
  assert.ok(Math.abs(M.poseFromLandmarks(lm).yaw) > M.QUALITY_LIMITS.max_yaw);
  const tilted = frontalLandmarks();
  tilted[263] = { x: 0.6, y: 0.5 };
  assert.ok(Math.abs(M.poseFromLandmarks(tilted).roll) > M.QUALITY_LIMITS.max_roll);
});

test("quality gate: same rules and order as the server", () => {
  const good = { brightness: 140, sharpness: 300, yaw: 2, pitch: -3, roll: 1, face_width_ratio: 0.5 };
  assert.deepEqual(M.qualityProblems(good), []);
  assert.deepEqual(M.qualityProblems({ ...good, brightness: 30, yaw: 30 }), ["too_dark", "angled"]);
  assert.deepEqual(M.qualityProblems({ ...good, brightness: 240, sharpness: 10 }), ["too_bright", "blurry"]);
  assert.deepEqual(M.qualityProblems({ ...good, face_width_ratio: 0.1 }), ["too_far"]);
  assert.deepEqual(M.qualityProblems({ ...good, face_width_ratio: 0.95 }), ["too_close"]);
  for (const code of ["too_dark", "too_bright", "blurry", "angled", "too_far", "too_close"]) {
    assert.ok(M.QUALITY_MESSAGES[code].length > 10);
  }
});

test("measureQuality on a dark synthetic frame", () => {
  const img = makeImage(100, 100, () => [20, 20, 20]);
  const q = M.measureQuality(img, frontalLandmarks(), null);
  assert.ok(q.brightness < M.QUALITY_LIMITS.min_brightness);
  assert.ok(M.qualityProblems(q).includes("too_dark"));
  assert.ok(M.qualityProblems(q).includes("blurry"));
});

test("region stats: uniform skin has no spread and no shine", () => {
  const img = makeImage(50, 50, () => [180, 130, 100]);
  const stats = M.regionStats(img, [square(10, 10, 40, 40)]);
  assert.equal(stats.count, 900);
  close(stats.l_std, 0, 1e-9);
  assert.equal(stats.shine_fraction, 0);
});

test("region stats: bright colourless spots count as shine", () => {
  // 1 pixel in 20 is a white highlight.
  const img = makeImage(40, 40, (x, y) => ((y * 40 + x) % 20 === 0 ? [250, 250, 250] : [150, 105, 80]));
  const stats = M.regionStats(img, [square(0, 0, 40, 40)]);
  close(stats.shine_fraction, 0.05, 0.001);
});

test("region stats: uneven tone raises the lightness spread", () => {
  const even = M.regionStats(makeImage(40, 40, () => [150, 105, 80]), [square(0, 0, 40, 40)]);
  const patchy = M.regionStats(makeImage(40, 40, (x) => (x < 20 ? [150, 105, 80] : [110, 75, 55])), [square(0, 0, 40, 40)]);
  assert.ok(patchy.l_std > even.l_std + 4);
});

// A synthetic "face": T-zone on top, cheeks below, under-eye strips in between.
function syntheticFace({ cheekRed = 0, underEyeDarker = 0 } = {}) {
  const skin = [160, 115, 85];
  const polygons = {
    forehead: square(30, 5, 70, 20),
    nose: square(45, 20, 55, 50),
    under_eye_right: square(20, 25, 40, 32),
    under_eye_left: square(60, 25, 80, 32),
    cheek_right: square(10, 40, 40, 70),
    cheek_left: square(60, 40, 90, 70)
  };
  const image = makeImage(100, 80, (x, y) => {
    const inUnderEye = y >= 25 && y < 32 && ((x >= 20 && x < 40) || (x >= 60 && x < 80));
    const inCheek = y >= 40 && y < 70 && ((x >= 10 && x < 40) || (x >= 60 && x < 90));
    if (inUnderEye) return skin.map((c) => c - underEyeDarker);
    if (inCheek) return [skin[0] + cheekRed, skin[1] - cheekRed / 2, skin[2] - cheekRed / 4];
    return skin;
  });
  return { image, polygons };
}

test("measureFace sends exactly the agreed numbers", () => {
  const { image, polygons } = syntheticFace();
  const m = M.measureFace(image, polygons);
  assert.deepEqual(Object.keys(m).sort(), [...M.MEASUREMENT_KEYS].sort());
  close(m.cheek_a_mean - m.tzone_a_mean, 0, 0.01, "no redness");
  close(m.cheek_l_mean - m.under_eye_l_mean, 0, 0.01, "no dark circles");
});

test("measureFace sees redder cheeks and darker under-eyes", () => {
  const { image, polygons } = syntheticFace({ cheekRed: 30, underEyeDarker: 40 });
  const m = M.measureFace(image, polygons);
  assert.ok(m.cheek_a_mean - m.tzone_a_mean > 6, "redness difference");
  assert.ok(m.cheek_l_mean - m.under_eye_l_mean > 12, "dark circle difference");
});

test("measureFace returns null when a region is out of frame", () => {
  const { image, polygons } = syntheticFace();
  assert.equal(M.measureFace(image, { ...polygons, cheek_right: [], cheek_left: [] }), null);
});

test("regionPolygons maps normalised landmarks to pixels", () => {
  const lm = Array.from({ length: 478 }, () => ({ x: 0.5, y: 0.5 }));
  M.REGION_LANDMARKS.forehead.forEach((index, n) => {
    lm[index] = { x: 0.2 + (n % 2) * 0.4, y: 0.1 + (n % 4 < 2 ? 0 : 0.1) };
  });
  const forehead = M.regionPolygons(lm, 200, 100).forehead;
  assert.equal(forehead.length, 4);
  assert.ok(M.pointInPolygon(80, 15, forehead));
});

test("pose from the matrix: pitch, composed rotations, scale and a flipped model", () => {
  const rad = (d) => d * Math.PI / 180;
  function matrix(yaw, pitch, roll, scale) {
    // R = Rz(roll) * Ry(yaw) * Rx(pitch), stored column-major, uniformly scaled.
    const [cy, sy, cp, sp, cr, sr] = [Math.cos(rad(yaw)), Math.sin(rad(yaw)), Math.cos(rad(pitch)), Math.sin(rad(pitch)),
      Math.cos(rad(roll)), Math.sin(rad(roll))];
    const R = [
      [cr * cy, cr * sy * sp - sr * cp, cr * sy * cp + sr * sp],
      [sr * cy, sr * sy * sp + cr * cp, sr * sy * cp - cr * sp],
      [-sy, cy * sp, cy * cp]
    ];
    const m = new Array(16).fill(0);
    for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) m[c * 4 + r] = R[r][c] * scale;
    m[12] = 3; m[13] = -2; m[14] = -40; m[15] = 1;
    return m;
  }
  const pose = M.poseFromMatrix(matrix(10, -8, 5, 3.5));
  close(pose.yaw, 10, 1e-6); close(pose.pitch, -8, 1e-6); close(pose.roll, 5, 1e-6);
  // A model whose axes are flipped by 180 degrees about X still reads as frontal.
  const flipped = M.poseFromMatrix(matrix(0, 180, 0, 1));
  close(Math.abs(flipped.pitch), 0, 1e-6);
});

test("roll from landmarks uses pixel geometry", () => {
  const lm = frontalLandmarks();
  lm[263] = { x: 0.6, y: 0.4 + 0.2 * 0.75 * Math.tan(10 * Math.PI / 180) };
  close(M.poseFromLandmarks(lm, 0.75).roll, 10, 1e-6);
});

test("face must be fully inside the frame", () => {
  assert.ok(M.faceInFrame(frontalLandmarks()));
  const cut = frontalLandmarks();
  cut[152] = { x: 0.5, y: 0.995 };
  assert.ok(!M.faceInFrame(cut));
});

test("shine is found on brown skin too", () => {
  // Base around L* 35; 1 pixel in 20 is a soft highlight around L* 72 (well below the old L* 75 floor).
  const base = [110, 70, 50], highlight = [185, 172, 166];
  const baseL = M.rgbToLab(...base)[0], highL = M.rgbToLab(...highlight)[0];
  assert.ok(baseL < 40 && highL < 75 && highL > 60, `${baseL} ${highL}`);
  const img = makeImage(40, 40, (x, y) => ((y * 40 + x) % 20 === 0 ? highlight : base));
  close(M.regionStats(img, [square(0, 0, 40, 40)]).shine_fraction, 0.05, 0.001);
});

test("buildPayload carries the version and rounded quality", () => {
  const payload = M.buildPayload({ tzone_shine_fraction: 0.01 }, { brightness: 140.123456 });
  assert.equal(payload.version, M.MEASUREMENT_VERSION);
  assert.equal(payload.quality.brightness, 140.123);
  assert.ok(!("photo" in payload));
});
