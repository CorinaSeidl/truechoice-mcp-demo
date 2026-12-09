# TrueChoice Product Intelligence MCP demo

A standalone TypeScript MCP portfolio demo built around the product lookup and structured search pattern from TrueChoice Index. The public demo uses two fictional products and runs over local stdio. It contains synthetic evidence and no production integrations.

[Browse Corina Seidl’s technical portfolio](https://github.com/CorinaSeidl/technical-portfolio) for the Pipeline, Platform, Execution Control Plane, and Domain Health API.

## See the server in action

The test client asks for a synthetic oat product by SKU. The server returns the measurement, its source page and lot scope, and a gap in coverage. The same run shows the structured error for a missing SKU.

![Excerpt from an actual TrueChoice MCP protocol test run showing source-linked evidence, a coverage gap, and the missing-SKU error](https://raw.githubusercontent.com/CorinaSeidl/technical-portfolio/main/assets/mcp-server-in-action.png)

## Run the protocol walkthrough

Run with Node.js 22 or newer.

```sh
npm ci
npm test
```

The walkthrough starts the server as a child process, connects an MCP client, lists the tools, retrieves a source-attributed fixture, runs a category search and checks the missing-record error. It needs no credentials.

| Tool | Behavior |
| --- | --- |
| `get_product_intelligence` | Looks up a stable synthetic SKU and returns evidence source, page, scope and coverage gaps. |
| `search_products` | Filters by exact category and returns results in stable SKU order. |

The SDK handles tool discovery, transport, and argument validation. The service reads an in-memory fixture. The demo exposes only read tools and starts no HTTP listener. This is a portfolio implementation of the MCP interface. The production service uses different data and transport.

## Interactive MCP walkthrough

After `npm ci` and `npm run build`, use the [official MCP Inspector](https://github.com/modelcontextprotocol/inspector) to connect to the local server. The tool names are protocol operations, not shell commands.

```sh
npx @modelcontextprotocol/inspector --cli node dist/index.js --method tools/list
npx @modelcontextprotocol/inspector --cli node dist/index.js --method tools/call --tool-name get_product_intelligence --tool-arg identifier=synthetic-oat-001
npx @modelcontextprotocol/inspector --cli node dist/index.js --method tools/call --tool-name search_products --tool-arg category=food
npx @modelcontextprotocol/inspector --cli node dist/index.js --method tools/call --tool-name get_product_intelligence --tool-arg identifier=missing
```

The first command lists two tools. The second returns synthetic moisture evidence (6.2%, fixture-report-01, page 2, synthetic lot A) and an explicit coverage gap. The third returns the food-category match. The last returns `isError: true` with `not_found`; this is expected. Inspector is an optional external client, not a dependency of the demo. Check its Node.js requirements before use.

For a graphical walkthrough, launch:

```sh
npx @modelcontextprotocol/inspector node dist/index.js
```

Open the local URL printed in the terminal, connect via stdio, list tools, and invoke them with the same arguments.

## Architecture and verification

```mermaid
flowchart TD
  A[MCP client or Inspector] <-->|stdio / JSON-RPC| B[TypeScript MCP server]
  B --> C[Schema-validated read tools]
  C --> D[In-memory synthetic fixtures]
  D --> E[Evidence and coverage gaps]
```

- [Server entry point](src/index.ts): MCP tool registration and local transport.
- [Protocol integration test](src/demo.ts): starts the server, connects a real MCP client, asserts tool discovery, successful retrieval, category filtering and missing-record handling.
- Run `npm test` to reproduce the asserted protocol path; run `npm audit` separately to inspect dependency advisories.

The demo is not a production deployment, certification, or independent verification of a real product. It has no production credentials, remote HTTP listener or write tools. Passing the integration test does not establish dependency security.

## Two-minute demo guide

| Time | Action |
| --- | --- |
| 0:00–0:20 | Explain the business problem and synthetic-data boundary. |
| 0:20–0:40 | Connect Inspector and list the two tools. |
| 0:40–1:10 | Look up the oat SKU and highlight source, page, scope and coverage gap. |
| 1:10–1:30 | Search the food category. |
| 1:30–1:50 | Request a missing SKU and show the structured error. |
| 1:50–2:00 | Point to the integration test and explain the limits of the demo. |

