// FA-10: unit tests for static/fashion/suit.js (the picture's show/hide rules).
// Run: node --test app/fashion/tests/js/suit.test.js
"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const path = require("node:path");

const S = require(path.join(__dirname, "..", "..", "..", "static", "fashion", "suit.js"));

const design = { breasting: "single", buttons: "two", lapel: "notch", lapel_width: "medium" };
const valueOf = (group) => design[group] || "";

test("a layer shows only when every clause matches", () => {
  assert.equal(S.matches("breasting=single;buttons=two,three", valueOf), true);
  assert.equal(S.matches("breasting=single;buttons=three", valueOf), false);
  assert.equal(S.matches("breasting=double_6x2", valueOf), false);
  assert.equal(S.matches("lapel=notch;lapel_width=medium;breasting=single", valueOf), true);
});

test("a rule without a value never matches, an empty rule always does", () => {
  assert.equal(S.matches("breasting", valueOf), false);
  assert.equal(S.matches("pieces=three", valueOf), false);
  assert.equal(S.matches("", valueOf), true);
});

test("only six-digit hex colours are painted", () => {
  assert.equal(S.isHex("#1F2A44"), true);
  ["red", "#fff", "#1F2A44;", "url(x)", "", null, undefined].forEach((colour) => assert.equal(S.isHex(colour), false));
});

test("double-breasted switches a notch lapel to peak", () => {
  assert.equal(S.lapelFor("double_6x2", "notch"), "peak");
  assert.equal(S.lapelFor("double_6x2", "shawl"), "shawl");
  assert.equal(S.lapelFor("single", "notch"), "notch");
});

test("edge cases of the rule grammar (the server never emits these)", () => {
  assert.equal(S.matches("breasting=single;", valueOf), false);   // trailing ';' never shows
  assert.equal(S.matches("a=b=c", valueOf), false);
  assert.equal(S.matches("pieces=", () => ""), true);              // empty value matches an unchecked group
  assert.equal(S.lapelFor("double_6x2", ""), "");
});
