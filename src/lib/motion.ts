/** Starts scroll scenes, unless the visitor turned the animations off. */
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Lenis from "lenis";

gsap.registerPlugin(ScrollTrigger);

export { gsap, ScrollTrigger };

/** Set before the first paint by the base layout. The button for it is in the footer. */
const still = "still" in document.documentElement.dataset;

/**
 * Every page is built in its finished state, and `scene` takes it apart. It runs again when the
 * screen gets wide or narrow, and GSAP puts everything back first.
 */
export function startMotion(scene: (media: { wide: boolean }) => void | (() => void)) {
  if (still) return;
  gsap.matchMedia().add({ any: "all", wide: "(min-width: 64rem)" }, ({ conditions }) =>
    scene({ wide: conditions!.wide! }),
  );
}

/**
 * Smooth scrolling, on computers with a mouse only. This one does follow the system's setting for
 * less motion, because it moves the whole page. The base layout calls it once.
 */
export function startSmoothScroll() {
  if (still) return;
  const fits = "(min-width: 64rem) and (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)";
  gsap.matchMedia().add(fits, () => {
    const lenis = new Lenis({ anchors: true });
    const tick = (time: number) => lenis.raf(time * 1000);
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    return () => {
      gsap.ticker.remove(tick);
      lenis.destroy();
    };
  });
}
