/** Which parts of a church are paid for. Gifts fill the building in the order it gets built. */

export type State = "funded" | "partial" | "open";
export type Funded<T> = T & { state: State; percent: number };

/** `parts` have to be in order of construction. */
export function fundParts<T extends { priceUsd: number }>(parts: T[], raisedUsd: number): Funded<T>[] {
  let left = raisedUsd;
  return parts.map((part) => {
    const paid = Math.min(Math.max(left, 0), part.priceUsd);
    left -= part.priceUsd;
    const state = paid === part.priceUsd ? "funded" : paid > 0 ? "partial" : "open";
    // A part that isn't paid for yet never reads as 100%, and one that has started never reads as 0%.
    const percent =
      state === "partial"
        ? Math.min(Math.max(Math.round((paid / part.priceUsd) * 100), 1), 99)
        : state === "funded"
          ? 100
          : 0;
    return { ...part, state, percent };
  });
}

/** What's left to raise, never below zero. */
export const leftToRaise = (goalUsd: number, raisedUsd: number) => Math.max(goalUsd - raisedUsd, 0);
