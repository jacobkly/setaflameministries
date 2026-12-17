/** Starts scroll scenes, unless the visitor asked for less motion. */
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Lenis from "lenis";

gsap.registerPlugin(ScrollTrigger);

export { gsap, ScrollTrigger };

const CONDITIONS = {
  motion: "(prefers-reduced-motion: no-preference)",
  wide: "(min-width: 64rem)",
  mouse: "(hover: hover) and (pointer: fine)",
};

/**
 * Every page is built in its finished state. `scene` only runs when motion is welcome, and GSAP
 * puts everything back if the visitor turns reduced motion on halfway.
 */
export function startMotion(scene: (media: { wide: boolean }) => void | (() => void)) {
  gsap.matchMedia().add(CONDITIONS, (context) => {
    const { motion, wide } = context.conditions!;
    if (motion) return scene({ wide });
  });
}

/** Smooth scrolling, on computers with a mouse only. The base layout calls this once. */
export function startSmoothScroll() {
  gsap.matchMedia().add(CONDITIONS, (context) => {
    const { motion, wide, mouse } = context.conditions!;
    if (!motion || !wide || !mouse) return;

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
