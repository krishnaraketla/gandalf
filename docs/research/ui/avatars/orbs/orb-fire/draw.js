// Fire in glass: the picture Krishna chose (drawn by Nano Banana 3), set moving. Its fire, cut from the heart of the
// ball, turns behind the glass like a globe, so the flames always rise, and licks upward; the glass, its rim and its
// reflections, is the picture's own and stays where the light is. Round at rest, a living blob while he works.
const at = file => new URL(file, import.meta.url).href;  // the pictures beside this file
const FIRE = at("fire.webp"), GLASS = at("glass.webp"), LENS = at("lens.png"), FLOW = at("flow.png"), SWELL = at("swell.png");

// Noise slid by exactly one repeat of itself, so it loops unseen: up through the flames, or drifting under the glass.
const rise = seconds => `<feImage href="${FLOW}" x="-.25" y="-.25" width="1.5" height="3" preserveAspectRatio="none" result="flow">
  <animate attributeName="y" values="-.25;-1.25" dur="${seconds}s" repeatCount="indefinite"/></feImage>`;
const drift = seconds => `<feImage href="${SWELL}" x="-.25" y="-.25" width="2.5" height="2.5" preserveAspectRatio="none" result="swell">
  <animate attributeName="x" values="-.25;-1.25" dur="${seconds}s" repeatCount="indefinite"/>
  <animate attributeName="y" values="-.25;-1.25" dur="${seconds * 1.37}s" repeatCount="indefinite"/></feImage>`;
const displace = (from, by, scale, result = "") =>
  `<feDisplacementMap in="${from}" in2="${by}" scale="${scale}" xChannelSelector="R" yChannelSelector="G" result="${result}"/>`;
const filter = (id, box, body) => `<filter id="orb-fire-${id}" ${box} primitiveUnits="objectBoundingBox" color-interpolation-filters="sRGB">${body}</filter>`;

// The fire, bent round the globe and (but for the still one) licking; then the glass, from all but round to melting.
// Every size is a fraction of the element's box.
const globe = `<feImage href="${LENS}" width="1" height="1" preserveAspectRatio="none" result="lens"/>${displace("SourceGraphic", "lens", 1.1, "globe")}`;
const fire = (id, seconds, scale) => filter(id, 'x="0" y="0" width="1" height="1"', globe + (seconds ? rise(seconds) + displace("globe", "flow", scale) : ""));
// Chrome moves pixels whole, so a bent edge would step: half a pixel of blur smooths it (fire is soft anyway).
const glass = (id, seconds, scale) => filter(id, 'x="-.2" y="-.2" width="1.4" height="1.4"',
  drift(seconds) + displace("SourceGraphic", "swell", scale, "moved") + '<feGaussianBlur in="moved" stdDeviation=".005"/>');

// Made once for the page, not in every avatar: a filter inside an avatar that is hidden would fail all the others.
if (!document.getElementById("orb-fire-still")) document.body.insertAdjacentHTML("beforeend",
  `<svg width="0" height="0" aria-hidden="true" style="position:absolute">${fire("still")}${fire("flame", 2.6, .06)}${fire("blaze", 1.1, .1)}${
    glass("rest", 16, .035)}${glass("wobble", 6, .11)}${glass("surge", 3, .16)}${glass("melt", 1.6, .24)}</svg>`);

export default {
  id: "orb-fire", name: "Fire in glass", says: "Real fire in a ball of clear glass: round at rest, a living blob at work.",
  draw: () => `<i class="glow"></i><b class="ball"><b class="fire"><b class="turn">${`<img src="${FIRE}" alt="">`.repeat(3)}</b></b>
    <i class="shade"></i><i class="flash"></i><img class="glass" src="${GLASS}" alt=""></b><i class="bloom"></i>`,
};
