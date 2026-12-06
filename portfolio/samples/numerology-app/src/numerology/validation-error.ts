export type InputErrorCode =
  | "invalid_shape"
  | "invalid_person_id"
  | "invalid_name_type"
  | "empty_name"
  | "unsupported_name_character"
  | "invalid_letter"
  | "invalid_middle_names"
  | "invalid_date"
  | "invalid_timezone"
  | "birth_after_as_of";

// Only static codes and schema paths belong here, never submitted values or keys.
export class InputValidationError extends TypeError {
  constructor(
    readonly code: InputErrorCode,
    readonly path: string,
  ) {
    super(`Invalid input at ${path}: ${code}.`);
    this.name = "InputValidationError";
  }
}
