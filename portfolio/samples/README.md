# Run the portfolio samples

These are focused extracts from the source projects. The examples use synthetic inputs and local test adapters.

## TypeScript and XR interaction logic

From the repository root, with Node.js 22 or later:

```sh
npm ci
npx tsc -p portfolio/samples/tsconfig.json
node --test dist/samples/numerology-app/calculation.test.js \
  dist/samples/SouCraft-Apotheca/client/src/lib/checkout-status.test.js \
  portfolio/samples/vr-temple/tests/commands.test.mjs
```

## Python orchestration and paper simulation

With Python 3.12, install the test dependencies in a virtual environment:

```sh
python -m pip install 'pytest==8.4.2' 'pydantic==2.14.4'
(cd portfolio/samples/operations-os && python -m pytest -q)
(cd portfolio/samples/market-edge-lab && python -m pytest -q)
```

## F2M and App Starter Template

Both source projects use the same validator. The sample runs it against temporary, invented handoff files.

```sh
python portfolio/samples/f2m/check_handoff.py
```
