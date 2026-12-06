# TrueChoice Platform

The platform connects private brand evidence review to versioned public records and a read-only developer API. The application uses Next.js and Supabase. Its local browser harness uses synthetic accounts and in-memory adapters.

## Architecture and authority

| Actor or layer | Responsibility |
| --- | --- |
| Brand | Files a document, reviews a version, approves specific channels, or withdraws approval. |
| Independent verifier | Records notice evidence tied to the exact version. |
| Founder | Releases the verified version to an approved channel. |
| Publication store | Tracks version and channel state. Database tests exercise role boundaries and transaction behavior. |
| Reader | Sees the active version through the record page or read-only API. |

The authorization problem is a state transition problem as well as a permissions problem. The exact version and channel matter at each step. Keeping those transitions explicit makes it possible to test that an approval, an inspection, or a withdrawal has the intended effect.

## What the synthetic browser test verified

- The record stayed private after brand approval.
- A mismatched version hash did not satisfy notice verification.
- Matching synthetic evidence and founder release made the exact version readable.
- Withdrawal removed it from the public route again.

The Playwright journey ran in hosted CI alongside contract and database tests. It exercised synthetic notice evidence and did not send email or use a live Supabase project.

[Back to the technical portfolio](README.md)
