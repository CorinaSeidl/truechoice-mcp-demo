import { MASTER_NUMBERS } from "./constants.js";
import type {
  ChallengeNumber,
  CoreNumber,
  NumerologyNumber,
  RootNumber,
} from "./types.js";

function digitSum(n: number): number {
  return [...String(n)].reduce((sum, digit) => sum + Number(digit), 0);
}

function reduce(n: number, preserveMasters: boolean, allowZero: boolean) {
  if (!Number.isSafeInteger(n) || n < (allowZero ? 0 : 1)) {
    throw new RangeError("Expected a safe integer in the allowed range.");
  }
  const trace = [String(n)];
  let value = n;
  while (value > 9) {
    if (preserveMasters && MASTER_NUMBERS.some((master) => master === value))
      break;
    const next = digitSum(value);
    trace.push(`${[...String(value)].join(" + ")} = ${next}`);
    value = next;
  }
  let root = value;
  while (root > 9) root = digitSum(root);
  return { value, root, compound: n, trace };
}

export function reduceCore(n: number): NumerologyNumber<CoreNumber> {
  return reduce(n, true, false) as NumerologyNumber<CoreNumber>;
}

export function reduceCycle(n: number): NumerologyNumber<RootNumber> {
  return reduce(n, false, false) as NumerologyNumber<RootNumber>;
}

export function reduceChallenge(n: number): NumerologyNumber<ChallengeNumber> {
  return reduce(n, false, true) as NumerologyNumber<ChallengeNumber>;
}
