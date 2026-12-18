// Gandalf: real fire in a ball of clear glass, drawn by Nano Banana 3 and set moving. <gandalf-orb> draws itself, and its
// data-state (thinking, working, casting, forging, signal or still; none is at rest) picks its motion in css/orb.css.
// The SVG filters that bend the fire and the glass go on the page once: in Chrome, a filter inside a hidden orb breaks the rest.
const at = name => `/static/orb/${name}`;
const rise = seconds => `<feImage href="${at("flow.png")}" x="-.25" y="-.25" width="1.5" height="3" preserveAspectRatio="none" result="flow">
  <animate attributeName="y" values="-.25;-1.25" dur="${seconds}s" repeatCount="indefinite"/></feImage>`;
const drift = seconds => `<feImage href="${at("swell.png")}" x="-.25" y="-.25" width="2.5" height="2.5" preserveAspectRatio="none" result="swell">
  <animate attributeName="x" values="-.25;-1.25" dur="${seconds}s" repeatCount="indefinite"/>
  <animate attributeName="y" values="-.25;-1.25" dur="${seconds * 1.37}s" repeatCount="indefinite"/></feImage>`;
const displace = (from, by, scale, result = "") =>
  `<feDisplacementMap in="${from}" in2="${by}" scale="${scale}" xChannelSelector="R" yChannelSelector="G" result="${result}"/>`;
const filter = (id, box, body) => `<filter id="orb-${id}" ${box} primitiveUnits="objectBoundingBox" color-interpolation-filters="sRGB">${body}</filter>`;

// The fire is bent round like a globe, then licks upward, unless he is still
const globe = `<feImage href="${at("lens.png")}" width="1" height="1" preserveAspectRatio="none" result="lens"/>${displace("SourceGraphic", "lens", 1.1, "globe")}`;
const fire = (id, seconds, scale) => filter(id, 'x="0" y="0" width="1" height="1"', globe + (seconds ? rise(seconds) + displace("globe", "flow", scale) : ""));
// The glass swells and gives. Chrome moves pixels whole, so a bent edge would step: half a pixel of blur smooths it.
const glass = (id, seconds, scale) => filter(id, 'x="-.2" y="-.2" width="1.4" height="1.4"',
  drift(seconds) + displace("SourceGraphic", "swell", scale, "moved") + '<feGaussianBlur in="moved" stdDeviation=".005"/>');
document.body.insertAdjacentHTML("beforeend", `<svg width="0" height="0" aria-hidden="true" style="position:absolute">${fire("still")}${
  fire("flame", 2.6, .06)}${fire("blaze", 1.1, .1)}${glass("rest", 16, .035)}${glass("wobble", 6, .11)}${glass("surge", 3, .16)}${glass("melt", 1.6, .24)}</svg>`);

// Three lengths of fire end to end, passing behind the glass; over them a shade, a flash for casting, and the glass itself
const INSIDE = `<i class="glow"></i><b class="ball"><b class="flames"><b class="strip">${`<img src="${at("fire.webp")}" alt="">`.repeat(3)}</b></b>
  <i class="shade"></i><i class="flash"></i><img class="glass" src="${at("glass.webp")}" alt=""></b><i class="bloom"></i>`;
customElements.define("gandalf-orb", class extends HTMLElement {
  connectedCallback() {
    if (this.firstChild) return;
    this.ariaHidden = "true";
    this.innerHTML = INSIDE;
  }
});
