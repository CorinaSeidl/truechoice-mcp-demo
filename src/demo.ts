import assert from "node:assert/strict";
import { fileURLToPath } from "node:url";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const client = new Client({ name: "portfolio-demo", version: "1.0.0" });
try {
  await client.connect(new StdioClientTransport({
    command: process.execPath,
    args: [fileURLToPath(new URL("./index.js", import.meta.url))],
  }));
  const { tools } = await client.listTools();
  assert.deepEqual(tools.map(({ name }) => name).sort(), ["get_product_intelligence", "search_products"]);

  const record = await client.callTool({ name: "get_product_intelligence", arguments: { identifier: "synthetic-oat-001" } });
  const search = await client.callTool({ name: "search_products", arguments: { category: "food" } });
  const missing = await client.callTool({ name: "get_product_intelligence", arguments: { identifier: "missing" } });
  assert.equal(record.isError, false);
  assert.match(JSON.stringify(record), /fixture-report-01/);
  assert.equal(search.isError, false);
  assert.match(JSON.stringify(search), /synthetic-oat-001/);
  assert.doesNotMatch(JSON.stringify(search), /synthetic-cup-001/);
  assert.equal(missing.isError, true);
  assert.match(JSON.stringify(missing), /not_found/);
  console.log(JSON.stringify({ tools: tools.map(({ name }) => name), record, search, missing }, null, 2));
} finally {
  await client.close();
}
