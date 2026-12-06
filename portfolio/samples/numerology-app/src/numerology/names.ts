import type { RootNumber } from "./types.js";
import { InputValidationError } from "./validation-error.js";

export interface NormalizedName {
  readonly original: string;
  readonly normalized: string;
}

export interface NameLetter {
  readonly letter: string;
  readonly value: RootNumber;
  readonly kind: "vowel" | "consonant";
}

export interface LetterSubtotal {
  // Zero represents an empty raw sum only; never pass it to reduceCore.
  readonly total: number;
  readonly trace: readonly string[];
}

export interface NameAnalysis extends NormalizedName, LetterSubtotal {
  readonly letters: readonly NameLetter[];
  readonly vowels: LetterSubtotal;
  readonly consonants: LetterSubtotal;
}

function asciiLetter(input: unknown): string {
  if (
    typeof input !== "string" ||
    input.length !== 1 ||
    !/^[A-Za-z]$/.test(input)
  ) {
    throw new InputValidationError("invalid_letter", "letter");
  }
  return input.toUpperCase();
}

export function letterValue(input: unknown): RootNumber {
  const letter = asciiLetter(input);
  return (((letter.charCodeAt(0) - 65) % 9) + 1) as RootNumber;
}

export function classifyLetter(input: unknown): NameLetter["kind"] {
  return "AEIOU".includes(asciiLetter(input)) ? "vowel" : "consonant";
}

// Conservative supported repertoire; unresolved transliteration is rejected.
// See D04. Do not uppercase first: that would silently expand ß to SS.
export function normalizeName(input: unknown): NormalizedName {
  if (typeof input !== "string") {
    throw new InputValidationError("invalid_name_type", "name");
  }
  let normalized = "";
  let followsLetter = false;
  for (const character of input.normalize("NFD")) {
    if (/^[A-Za-z]$/.test(character)) {
      normalized += character.toUpperCase();
      followsLetter = true;
    } else if (/^[\u0300-\u036f]$/.test(character) && followsLetter) {
      // Combining Diacritical Marks attached to a supported base letter.
    } else if (/^[\p{Zs}\p{P}]$/u.test(character)) {
      followsLetter = false;
    } else {
      throw new InputValidationError("unsupported_name_character", "name");
    }
  }
  if (normalized.length === 0) {
    throw new InputValidationError("empty_name", "name");
  }
  return { original: input, normalized };
}

function subtotal(letters: readonly NameLetter[]): LetterSubtotal {
  if (letters.length === 0) {
    return { total: 0, trace: ["No matching letters."] };
  }
  const total = letters.reduce((sum, letter) => sum + letter.value, 0);
  return {
    total,
    trace: [
      letters.map(({ letter, value }) => `${letter}=${value}`).join(", "),
      `${letters.map(({ value }) => value).join(" + ")} = ${total}`,
    ],
  };
}

// Component-local raw arithmetic only. name-profile.ts applies approved D03
// aggregation. This private result must not enter telemetry.
export function analyzeName(input: unknown): NameAnalysis {
  const name = normalizeName(input);
  const letters = [...name.normalized].map((letter) => ({
    letter,
    value: letterValue(letter),
    kind: classifyLetter(letter),
  }));
  return {
    ...name,
    letters,
    ...subtotal(letters),
    vowels: subtotal(letters.filter(({ kind }) => kind === "vowel")),
    consonants: subtotal(letters.filter(({ kind }) => kind === "consonant")),
  };
}
