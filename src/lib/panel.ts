/**
 * What the menu and the drawers share. A finger can pull one away: down for a drawer, to the right
 * for the menu. And it closes when the keyboard moves on to the page behind it.
 */

/** How far, as a share of the panel, or how fast, in pixels per millisecond, closes it. */
const FAR = 0.28;
const FAST = 0.45;

/** Wide screens show them in the page, where there's nothing to pull. */
const phones = matchMedia("(max-width: 63.99rem)");

export function closable(panel: HTMLElement, side: "down" | "right") {
  const along = (touch: Touch) => (side === "down" ? touch.clientY : touch.clientX);
  const across = (touch: Touch) => (side === "down" ? touch.clientX : touch.clientY);
  let start: Touch | null = null;
  let pulling = false;
  /** Where the finger was and when, for its speed at the end. */
  let last = { at: 0, time: 0 };
  let speed = 0;

  const release = () => {
    start = null;
    pulling = false;
    // Without these the panel goes on to where the styles want it: closed, or back in place.
    panel.style.removeProperty("translate");
    panel.style.removeProperty("transition");
  };

  panel.addEventListener(
    "touchstart",
    ({ touches, timeStamp }) => {
      const can = phones.matches && touches.length === 1 && (side === "right" || panel.scrollTop <= 0);
      start = can ? touches[0]! : null;
      if (start) last = { at: along(start), time: timeStamp };
      speed = 0;
    },
    { passive: true },
  );

  panel.addEventListener(
    "touchmove",
    (event) => {
      const touch = event.touches[0]!;
      if (!start) return;
      const distance = along(touch) - along(start);
      if (!pulling) {
        const other = Math.abs(across(touch) - across(start));
        if (Math.max(Math.abs(distance), other) < 8) return;
        // The other way is a scroll, and stays one until the finger lifts.
        if (distance <= other) return void (start = null);
        pulling = true;
        panel.style.transition = "none";
      }
      if (event.cancelable) event.preventDefault();
      if (event.timeStamp > last.time) {
        speed = (along(touch) - last.at) / (event.timeStamp - last.time);
        last = { at: along(touch), time: event.timeStamp };
      }
      const moved = Math.max(distance, 0);
      panel.style.translate = side === "down" ? `0 ${moved}px` : `${moved}px 0`;
    },
    { passive: false },
  );

  panel.addEventListener("touchend", ({ changedTouches, timeStamp }) => {
    if (!start || !pulling) return void (start = null);
    // A finger that rested before it let go didn't throw anything.
    if (timeStamp - last.time > 80) speed = 0;
    const distance = along(changedTouches[0]!) - along(start);
    const size = side === "down" ? panel.offsetHeight : panel.offsetWidth;
    release();
    if (distance > size * FAR || (speed > FAST && distance > 24)) panel.hidePopover();
  });
  panel.addEventListener("touchcancel", release);

  panel.addEventListener("focusout", ({ relatedTarget }) => {
    if (relatedTarget instanceof Node && !panel.contains(relatedTarget)) panel.hidePopover();
  });
}
