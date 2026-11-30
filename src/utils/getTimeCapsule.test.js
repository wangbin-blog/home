import assert from "node:assert/strict";
import test from "node:test";
import dayjs from "dayjs";
import { getTimeCapsule } from "./getTime.js";

test("day progress uses elapsed hours", () => {
  const { day } = getTimeCapsule(dayjs("2024-01-01 12:00:00"));

  assert.deepEqual(day, {
    name: "今日",
    total: 24,
    passed: 12,
    remaining: 12,
    percentage: "50.00",
  });
});

test("week progress starts at zero on Sunday", () => {
  const sunday = getTimeCapsule(dayjs("2024-01-07 23:30:00")).week;
  const saturday = getTimeCapsule(dayjs("2024-01-13 23:30:00")).week;

  assert.equal(sunday.passed, 0);
  assert.equal(sunday.remaining, 7);
  assert.equal(saturday.passed, 6);
  assert.equal(saturday.remaining, 1);
});

test("month progress accounts for leap year", () => {
  const { month } = getTimeCapsule(dayjs("2024-02-29 12:00:00"));

  assert.equal(month.total, 29);
  assert.equal(month.passed, 28);
  assert.equal(month.remaining, 1);
});

test("year progress accounts for leap day and year boundaries", () => {
  const leapDay = getTimeCapsule(dayjs("2024-02-29 12:00:00")).year;
  const lastDay = getTimeCapsule(dayjs("2024-12-31 23:59:59")).year;

  assert.equal(leapDay.total, 366);
  assert.equal(leapDay.passed, 59);
  assert.equal(leapDay.remaining, 307);
  assert.equal(lastDay.total, 366);
  assert.equal(lastDay.passed, 365);
  assert.equal(lastDay.remaining, 1);
  assert.equal(lastDay.percentage, "99.73");
});
