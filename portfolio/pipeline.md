# TrueChoice Pipeline

TrueChoice Index turns product evidence into source-attributed records for commerce. I designed the product record and provenance model and led the first API and MCP implementation. The pipeline implements evidence and publication rules as deterministic TypeScript functions.

## Architecture

1. A tagged, vendored specification defines schemas and executable conformance cases.
2. The projection builds a version for specific channels and applies the account's publication exclusions.
3. A private-identifier check refuses a version whose served bytes would contain restricted identifiers.
4. The projection keeps source references on permitted facts. The version hash is computed over the canonical served bytes.

A consumer can use the version hash to identify the exact output it received. Pinned inputs and explicit timestamps let the same inputs reproduce the same bytes.

## Synthetic walkthrough

[Download the 40-second walkthrough](TrueChoice_Pipeline_Synthetic_Walkthrough.mp4?raw=true)

The recorded run exercises the TypeScript projection with a synthetic publication fixture. Removing its exclusions triggered the identifier gate. With exclusions present, the first version retained source references and matched the expected bytes on repeat projection. The second synthetic record generated a different hash and matched its own expected bytes. The companion [MCP demo](../README.md) shows how downstream tools retrieve evidence references and gaps.

[Back to the technical portfolio](README.md)
