# Corina Seidl | Technical portfolio

[The technical portfolio now lives in its own repository](https://github.com/CorinaSeidl/technical-portfolio). This copy preserves links to the earlier portfolio and samples.

I build systems that make evidence, approvals, and execution traceable. These projects show the API, data contracts, and workflow controls behind that work.

| Project | What to review |
| --- | --- |
| [TrueChoice Product Intelligence MCP](../README.md) | Runnable TypeScript server with tool discovery, source-attributed lookup, structured search, and a protocol walkthrough. |
| [TrueChoice Pipeline](pipeline.md) | Versioned product evidence, exclusions, source references, and deterministic replay. Includes the synthetic walkthrough video. |
| [TrueChoice Platform](platform.md) | Full-stack architecture and the browser-tested journey from brand approval through independent verification, founder release, and withdrawal. |
| [TrueChoice Execution Control Plane](execution-control-plane.md) | Temporal recovery from persisted history, approval gates, and duplicate-effect assertions. |
| [Domain Health API](https://github.com/CorinaSeidl/domain-health-api) | TypeScript SPF, DMARC, and MX diagnostics with an OpenAPI contract and an [offline demo review branch](https://github.com/CorinaSeidl/domain-health-api/pull/12). |

The MCP and Domain Health API repositories contain runnable public code. The three TrueChoice case studies use synthetic examples and summarize verification performed in the private source repositories.

## More runnable code samples

| Project | What the sample demonstrates |
| --- | --- |
| [Numerology App](samples/numerology-app/calculation.test.ts) | Deterministic digit reduction with a calculation trace, input validation, leap-year handling, and timezone boundaries. |
| [SoulCraft Apotheca](samples/SouCraft-Apotheca/client/src/lib/checkout-status.test.ts) | Checkout polling while payment is pending, with explicit stop conditions for confirmation and exhausted retries. |
| [Operations OS](samples/operations-os/tests/test_operations_kernel.py) | A Python orchestration kernel with injected adapters, readiness gates, verification, write-back, and cleanup. Tests use synthetic outcomes and call no external integrations. |
| [F2M](samples/f2m/check_handoff.py) | A synthetic split-repo handoff that demonstrates the specification gate rejecting a missing production repo and accepting a complete handoff. |
| [App Starter Template](samples/app-starter-template/scripts/validate-spec.py) | The shared specification validator used by both the template and F2M. It checks required files and readiness metadata before implementation begins. |
| [VR Temple](samples/vr-temple/tests/commands.test.mjs) | The XR prototype's command parser and reversible state transitions. The checks cover the interaction logic. Headset and browser rendering are outside this sample. |
| [Market Edge Lab](samples/market-edge-lab/tests/test_simulator.py) | Decimal arithmetic and a paper-account test for a modeled net-positive opportunity. |

[Run the code samples](samples/README.md)
