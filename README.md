# TrueChoice Product Intelligence MCP demo

A standalone TypeScript MCP portfolio demo built around the product lookup and structured search pattern from TrueChoice Index. The public demo uses two fictional products and runs over local stdio. It contains synthetic evidence and no production integrations.

[Browse Corina Seidl’s technical portfolio](https://github.com/CorinaSeidl/technical-portfolio) for the Pipeline, Platform, Execution Control Plane, and Domain Health API.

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
