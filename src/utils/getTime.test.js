import assert from "node:assert/strict";
import { test } from "node:test";
import { siteDateStatistics } from "./getTime.js";

const date = (year, month, day) => new Date(year, month - 1, day);

test("borrows days from a longer start month", () => {
  assert.equal(
    siteDateStatistics(date(2026, 3, 31), date(2026, 4, 1)),
    "本站已经苟活了 0 年 0 月 1 天",
  );
});

test("handles leap day across a month boundary", () => {
  assert.equal(
    siteDateStatistics(date(2024, 2, 29), date(2024, 3, 1)),
    "本站已经苟活了 0 年 0 月 1 天",
  );
});

test("handles a year boundary", () => {
  assert.equal(
    siteDateStatistics(date(2025, 12, 31), date(2026, 1, 1)),
    "本站已经苟活了 0 年 0 月 1 天",
  );
});

test("keeps complete calendar years intact", () => {
  assert.equal(
    siteDateStatistics(date(2025, 11, 29), date(2026, 11, 29)),
    "本站已经苟活了 1 年 0 月 0 天",
  );
});

test("reports an invalid configured date", () => {
  assert.equal(siteDateStatistics(new Date("invalid"), date(2026, 11, 29)), "建站日期配置无效");
});
