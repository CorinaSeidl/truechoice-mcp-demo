import test from "node:test";
import assert from "node:assert/strict";
import { CHECKOUT_MAX_POLLS, shouldContinueCheckoutPolling } from "./checkout-status.js";

test("checkout polling continues while webhook completion is pending", () => {
  assert.equal(shouldContinueCheckoutPolling({ status: "pending" }, 0), true);
  assert.equal(shouldContinueCheckoutPolling({ status: "paid", customerEmail: "buyer@example.com" }, 0), false);
  assert.equal(shouldContinueCheckoutPolling({ status: "pending" }, CHECKOUT_MAX_POLLS), false);
});
