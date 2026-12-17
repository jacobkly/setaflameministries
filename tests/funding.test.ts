import assert from "node:assert/strict";
import { test } from "node:test";
import { fundParts, leftToRaise } from "../src/lib/funding.ts";

const parts = [{ priceUsd: 450 }, { priceUsd: 200 }, { priceUsd: 500 }];
const states = (raised: number) =>
  fundParts(parts, raised).map(({ state, percent }) => `${state} ${percent}`);

test("nothing raised leaves every part open", () => {
  assert.deepEqual(states(0), ["open 0", "open 0", "open 0"]);
});

test("money in the middle of a part fills it partly", () => {
  assert.deepEqual(states(550), ["funded 100", "partial 50", "open 0"]);
});

test("money that ends exactly on a part leaves the next one open", () => {
  assert.deepEqual(states(450), ["funded 100", "open 0", "open 0"]);
  assert.deepEqual(states(1150), ["funded 100", "funded 100", "funded 100"]);
});

test("more than the goal funds everything and leaves nothing to raise", () => {
  assert.deepEqual(states(5000), ["funded 100", "funded 100", "funded 100"]);
  assert.equal(leftToRaise(1150, 5000), 0);
  assert.equal(leftToRaise(1150, 450), 700);
});

test("a part never rounds up to finished or down to not started", () => {
  assert.deepEqual(states(449.99)[0], "partial 99");
  assert.deepEqual(states(0.5)[0], "partial 1");
});
