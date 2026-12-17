import assert from "node:assert/strict";
import { test } from "node:test";
import { embedUrl } from "../src/lib/zeffy.ts";

const embedded = "https://www.zeffy.com/embed/donation-form/abc-123?modal=true";

test("a form address turns into the one for the pop-up", () => {
  assert.equal(embedUrl("https://www.zeffy.com/en-US/donation-form/abc-123"), embedded);
  assert.equal(embedUrl("https://www.zeffy.com/donation-form/abc-123"), embedded);
});
