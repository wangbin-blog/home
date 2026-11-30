import assert from "node:assert/strict";
import { afterEach, mock, test } from "node:test";
import { getHitokoto, getOtherWeather } from "./index.js";

const jsonResponse = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });

const mockFetch = (body, status = 200) => {
  mock.method(globalThis, "fetch", async () => jsonResponse(body, status));
};

afterEach(() => {
  mock.restoreAll();
});

test("getHitokoto returns a valid response", async () => {
  const payload = { hitokoto: "测试一言", from: "测试来源" };
  mockFetch(payload);

  assert.deepEqual(await getHitokoto(), payload);
});

test("getHitokoto rejects HTTP errors", async () => {
  mockFetch({}, 503);

  await assert.rejects(getHitokoto(), /一言获取失败/);
});

test("getHitokoto rejects malformed data", async () => {
  mockFetch({ hitokoto: "缺少来源" });

  await assert.rejects(getHitokoto(), /一言数据格式无效/);
});

test("getOtherWeather returns a valid response", async () => {
  const payload = {
    province: "浙江省",
    district: "杭州市",
    weather: "晴",
    temperature: 20,
    wind_direction: "东南风",
    wind_power: "2级",
  };
  mockFetch(payload);

  assert.deepEqual(await getOtherWeather(), payload);
});

test("getOtherWeather rejects HTTP errors", async () => {
  mockFetch({}, 502);

  await assert.rejects(getOtherWeather(), /备用天气获取失败/);
});

test("getOtherWeather rejects malformed data", async () => {
  mockFetch({ province: "浙江省", weather: "晴" });

  await assert.rejects(getOtherWeather(), /备用天气数据格式无效/);
});
