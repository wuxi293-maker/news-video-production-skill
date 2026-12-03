import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

/**
 * Keep the family name independent from the font file's internal name.
 * The bundled Noto Sans SC variable font covers weights 100–900.
 */
export const FONT_FAMILY = "NewsVideoSans";
export const FONT_STACK = `"${FONT_FAMILY}", "Noto Sans CJK SC", "Source Han Sans SC", sans-serif`;

let started = false;

/**
 * Load the bundled font before Remotion captures any frame.
 * `loadFont` wraps the font fetch in delayRender/continueRender, so there is
 * no fallback-font flash. A missing font cancels the render instead of
 * silently switching to a different system font.
 */
export const loadNewsFonts = () => {
  if (started) {
    return;
  }
  started = true;

  loadFont({
    family: FONT_FAMILY,
    url: staticFile("fonts/NotoSansSC-VF.woff2"),
    weight: "100 900",
    style: "normal",
    display: "block",
    format: "woff2",
  }).catch((error) => {
    // loadFont already calls cancelRender on failure; log the actionable path.
    console.error(
      "Failed to load public/fonts/NotoSansSC-VF.woff2. " +
        "Keep the bundled font in the project; do not rely on system fonts.",
      error,
    );
  });
};
