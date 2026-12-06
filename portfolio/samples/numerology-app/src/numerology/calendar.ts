import type { AsOf, CalendarDate, Timezone } from "./types.js";

export function calendarDate(input: unknown): CalendarDate {
  if (typeof input !== "string" || input.length !== 10)
    throw new RangeError("Expected a calendar date string.");
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(input);
  if (!match)
    throw new RangeError("Expected a calendar date in YYYY-MM-DD format.");
  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  const max = days[month - 1];
  if (year < 1 || max === undefined || day < 1 || day > max) {
    throw new RangeError("Invalid calendar date.");
  }
  return input as CalendarDate;
}

export function timezone(input: unknown): Timezone {
  // Reject numeric offsets; the contract requires an IANA name or UTC.
  if (typeof input !== "string" || !/^[A-Za-z][A-Za-z0-9_+./-]*$/.test(input)) {
    throw new RangeError("Expected an IANA timezone.");
  }
  try {
    return new Intl.DateTimeFormat("en", { timeZone: input }).resolvedOptions()
      .timeZone as Timezone;
  } catch {
    throw new RangeError("Unknown timezone.");
  }
}

export function asOfLocalDate(date: string, zone: string): AsOf {
  return { asOfDate: calendarDate(date), timezone: timezone(zone) };
}

// The UI supplies an explicit instant. The engine never reads the system clock.
export function asOfInstant(instant: Date, zone: string): AsOf {
  if (!Number.isFinite(instant.getTime()))
    throw new RangeError("Invalid instant.");
  const tz = timezone(zone);
  const parts = new Intl.DateTimeFormat("en-US", {
    timeZone: tz,
    calendar: "gregory",
    numberingSystem: "latn",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(instant);
  const part = (kind: Intl.DateTimeFormatPartTypes) =>
    parts.find((item) => item.type === kind)?.value;
  return {
    asOfDate: calendarDate(
      `${part("year")?.padStart(4, "0")}-${part("month")}-${part("day")}`,
    ),
    timezone: tz,
  };
}
