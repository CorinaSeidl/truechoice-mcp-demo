import type { METHODOLOGY_VERSION, SCHEMA_VERSION } from "./constants.js";
import type { NameLetter } from "./names.js";

export type RootNumber = 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9;
export type CoreNumber = RootNumber | 11 | 22 | 33;
export type ChallengeNumber = 0 | RootNumber;

export interface NumerologyNumber<T extends number = CoreNumber> {
  readonly value: T;
  readonly root: T extends 0 ? 0 : RootNumber;
  readonly compound: number;
  readonly trace: readonly string[];
}

// A date-only value is never parsed as a UTC instant.
export type CalendarDate = string & { readonly __brand: "CalendarDate" };
export type Timezone = string & { readonly __brand: "Timezone" };

export interface AsOf {
  readonly asOfDate: CalendarDate;
  readonly timezone: Timezone;
}

export type MiddleNames =
  | { readonly status: "known"; readonly names: readonly string[] }
  | { readonly status: "none" }
  | { readonly status: "unknown" };

export interface PersonInput {
  readonly personId: string;
  readonly firstBirthName: string;
  readonly middleBirthNames: MiddleNames;
  readonly lastBirthName: string;
  readonly birthDate: CalendarDate;
}

// A connection uses the viewer's AsOf for both people.
// Do not demand the other person's timezone or duplicate fullBirthName input.
export interface ChartRequest {
  readonly person: PersonInput;
  readonly asOf: AsOf;
}

export type FullNameResult<T> =
  | { readonly completeness: "complete"; readonly value: T }
  | {
      readonly completeness: "incomplete";
      readonly reason: "unknown_middle_name";
      readonly provisional: T;
    };

// Empty vowel/consonant subsets are absent, never a zero core number.
export type NameSubsetResult =
  | { readonly status: "present"; readonly number: NumerologyNumber }
  | { readonly status: "absent"; readonly reason: "no_matching_letters" };

export interface ChartVersions {
  readonly methodologyVersion: typeof METHODOLOGY_VERSION;
  readonly schemaVersion: typeof SCHEMA_VERSION;
}

// Derived anniversaries can extend beyond the validated input-year range.
export interface GregorianDate {
  readonly year: number;
  readonly month: number;
  readonly day: number;
}

export interface NameComponent {
  readonly type: "first" | "middle" | "last";
  readonly index: number;
  readonly original: string;
  readonly normalized: string;
  readonly letters: readonly NameLetter[];
  readonly rawTotals: {
    readonly total: number;
    readonly vowels: number;
    readonly consonants: number;
  };
  readonly total: NumerologyNumber;
  readonly vowels: NameSubsetResult;
  readonly consonants: NameSubsetResult;
}

export interface LongTermCycle<I extends number> {
  readonly index: I;
  readonly number: NumerologyNumber;
  readonly startsAtAge: number;
  // Exclusive; omitted only for the final open-ended cycle.
  readonly endsAtAge?: number;
  readonly startsOn: GregorianDate;
  readonly endsBefore?: GregorianDate;
  readonly activeNow: boolean;
  readonly trace: readonly string[];
}

export type PeriodCycles = readonly [
  LongTermCycle<1>,
  LongTermCycle<2>,
  LongTermCycle<3>,
];
export type PinnacleCycles = readonly [
  LongTermCycle<1>,
  LongTermCycle<2>,
  LongTermCycle<3>,
  LongTermCycle<4>,
];
export type Challenges = readonly [
  NumerologyNumber<ChallengeNumber>,
  NumerologyNumber<ChallengeNumber>,
  NumerologyNumber<ChallengeNumber>,
  NumerologyNumber<ChallengeNumber>,
];

export interface Timing extends AsOf {
  readonly personalYear: NumerologyNumber<RootNumber>;
  readonly personalMonth: NumerologyNumber<RootNumber>;
  readonly personalDay: NumerologyNumber<RootNumber>;
  readonly universalYear: NumerologyNumber<RootNumber>;
  readonly universalMonth: NumerologyNumber<RootNumber>;
  readonly universalDay: NumerologyNumber<RootNumber>;
}

// Private calculation data. Not a public share or telemetry payload.
export interface NumerologyChart extends ChartVersions {
  readonly person: PersonInput;
  readonly core: {
    readonly lifePath: NumerologyNumber;
    readonly birthday: NumerologyNumber;
    readonly expression: FullNameResult<NumerologyNumber>;
    readonly soulUrge: FullNameResult<NameSubsetResult>;
    readonly personality: FullNameResult<NameSubsetResult>;
  };
  readonly nameComponents: {
    readonly first: NameComponent;
    readonly middle: readonly NameComponent[];
    readonly last: NameComponent;
  };
  readonly periods: PeriodCycles;
  readonly pinnacles: PinnacleCycles;
  readonly challenges: Challenges;
  readonly timing: Timing;
}
