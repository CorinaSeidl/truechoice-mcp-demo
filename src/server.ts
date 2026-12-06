import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const products = [
  {
    sku: "synthetic-oat-001", name: "Example Oat Powder", category: "food",
    evidence: [{ claim: "Moisture", value: 6.2, unit: "%", source: "fixture-report-01", page: 2, scope: "synthetic lot A" }],
    gaps: ["No evidence for other lots"],
  },
  {
    sku: "synthetic-cup-001", name: "Example Travel Cup", category: "housewares",
    evidence: [{ claim: "Capacity", value: 350, unit: "mL", source: "fixture-spec-02", page: 1, scope: "synthetic revision 1" }],
    gaps: ["No durability test in fixture"],
  },
];

const result = (value: object, isError = false) => ({
  content: [{ type: "text" as const, text: JSON.stringify(value) }],
  isError,
});

export function createServer() {
  const server = new McpServer({ name: "truechoice-mcp-demo", version: "1.0.0" });

  server.registerTool("get_product_intelligence", {
    description: "Read a synthetic product record with source evidence and coverage gaps.",
    inputSchema: { identifier: z.string().trim().min(1).max(80) },
  }, async ({ identifier }) => {
    const product = products.find(({ sku }) => sku === identifier);
    return product ? result({ synthetic: true, product }) : result({ error: "not_found" }, true);
  });

  server.registerTool("search_products", {
    description: "List synthetic products by optional exact category in stable SKU order.",
    inputSchema: {
      category: z.enum(["food", "housewares"]).optional(),
      limit: z.number().int().min(1).max(20).default(10),
    },
  }, async ({ category, limit }) => {
    const matches = products.filter((product) => category === undefined || product.category === category);
    matches.sort((a, b) => a.sku < b.sku ? -1 : a.sku > b.sku ? 1 : 0);
    return result({
      synthetic: true,
      total: matches.length,
      products: matches.slice(0, limit).map(({ sku, name, category, gaps }) => ({ sku, name, category, gaps })),
    });
  });
  return server;
}

export async function startServer() {
  await createServer().connect(new StdioServerTransport());
}
