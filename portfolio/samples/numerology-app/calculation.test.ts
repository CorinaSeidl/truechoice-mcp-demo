import assert from "node:assert/strict";
import test from "node:test";
import { asOfInstant, calendarDate } from "./src/numerology/calendar.js";
import { reduceChallenge, reduceCore, reduceCycle } from "./src/numerology/reduction.js";

test("calculation modes apply different rules to the same synthetic input", () => {
  assert.deepEqual(reduceCore(29), { value: 11, root: 2, compound: 29, trace: ["29", "2 + 9 = 11"] });
  assert.equal(reduceCycle(29).value, 2);
  assert.equal(reduceChallenge(0).value, 0);
  assert.throws(() => reduceCore(0), RangeError);
});

test("date validation applies leap rules and handles a timezone boundary", () => {
  assert.equal(calendarDate("2024-02-29"), "2024-02-29");
  assert.throws(() => calendarDate("2025-02-29"));
  assert.deepEqual(asOfInstant(new Date("2025-01-01T00:30:00Z"), "America/Los_Angeles"), {
    asOfDate: "2024-12-31",
    timezone: "America/Los_Angeles",
  });
});
