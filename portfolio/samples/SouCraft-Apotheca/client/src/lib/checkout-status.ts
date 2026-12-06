export type CheckoutOrderState = { status: string; customerEmail?: string | null };

export const CHECKOUT_MAX_POLLS = 10;
export const CHECKOUT_POLL_INTERVAL_MS = 2_000;

export function shouldContinueCheckoutPolling(order: CheckoutOrderState, pollCount: number): boolean {
  return order.status !== "paid" && pollCount < CHECKOUT_MAX_POLLS;
}
