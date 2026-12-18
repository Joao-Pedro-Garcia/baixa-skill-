// The night sky over a site for the date and time on the page: the stars of the Yale Bright Star Catalogue (stars.bin from make_stars.py),
// the bright planets, the Moon at its place with its phase, and the Milky Way.  Low-precision formulas, good to a few tenths of a degree -
// enough to see the sky as it stands, not for navigation:
//   sidereal time  GMST = 280.46061837 + 360.98564736629 (JD - 2451545)
//   Moon           the main terms of the lunar theory (Meeus, Astronomical Algorithms ch. 47, truncated), parallax for the observer
//   Sun            mean longitude + equation of centre (for the Moon's lit side; the page's own sun formula moves the daylight)
//   planets        JPL "Keplerian elements for approximate positions of the major planets" (Standish), 1800 - 2050
//   Milky Way      a band along the galactic equator, brighter towards the centre, patchy, with the Cygnus rift; drawn, not measured
// Directions are built in equatorial J2000 and turned into the page's three.js frame by one matrix (equatorial -> horizon -> model -> three).
// Frames assumed (the skill's threejs.md): model metres (x, y, z up), three.js = (x, z, -y); site = { lat, lon (deg, east +), north_deg (the compass
// bearing of model +x) }.  Precession (0.4 deg since 2000) and nutation are left out.  Checked in one case against the 2024 total eclipse,
// a full moon, Polaris, the 2020 Jupiter-Saturn conjunction, a Venus elongation and Mars / Jupiter oppositions.
// Use:  const sky = new NightSky(await (await fetch("stars.bin")).arrayBuffer(), site, { maxMag: 6.5, moonScale: 1.5 }); scene.add(sky.group);
//       each frame: const st = sky.update(julian(year, doy, clock, tz), sunElevationDeg, renderer.getPixelRatio(), seconds);
//       st.moonDir (three.js unit vector), st.moonBright (0..1) can drive a moonlight DirectionalLight; st.age / phaseName(st.age) for a label.
// Hide three.js's Sky below about -5 deg sun elevation (it turns purple) and give the scene a dark background colour.
import * as THREE from "three";
const R = Math.PI / 180;

/** Julian date of day-of-year doy, clock = local time (h) at the site, tz = the site's offset from UTC (h, e.g. 9 for Japan) */
export function julian(year, doy, clock, tz = 9) { return (Date.UTC(year, 0, doy) + (clock - tz) * 3600e3) / 864e5 + 2440587.5; }

/** equatorial (x to RA 0h, z to the north celestial pole) -> three.js world, for an observer at lat / lon (deg) at jd; north = compass of model +x */
export function eqToThree(jd, lat, lon, north) {
  const lst = ((280.46061837 + 360.98564736629 * (jd - 2451545.0) + lon) % 360 + 360) % 360 * R, cl = Math.cos(lst), sl = Math.sin(lst);
  const sp = Math.sin(lat * R), cp = Math.cos(lat * R), a = north * R, b = (90 - north) * R;
  const Rz = new THREE.Matrix3().set(cl, sl, 0, -sl, cl, 0, 0, 0, 1);                 // -> hour-angle frame (x to the meridian, y east, z pole)
  const A = new THREE.Matrix3().set(-sp, 0, cp, 0, 1, 0, cp, 0, sp);                  // -> north, east, up
  const B = new THREE.Matrix3().set(Math.cos(a), Math.cos(b), 0, Math.sin(a), -Math.sin(b), 0, 0, 0, 1);      // -> model (x, y, z up)
  const C = new THREE.Matrix3().set(1, 0, 0, 0, 0, 1, 0, -1, 0);                       // -> three (x, z, -y)
  return C.multiply(B).multiply(A).multiply(Rz);
}
const eclToEq = (lam, beta, eps) => new THREE.Vector3(Math.cos(beta) * Math.cos(lam), Math.cos(eps) * Math.cos(beta) * Math.sin(lam) - Math.sin(eps) * Math.sin(beta),
                                                       Math.sin(eps) * Math.cos(beta) * Math.sin(lam) + Math.cos(eps) * Math.sin(beta));
/** Sun and Moon (geocentric, equatorial unit vectors), the Moon's distance (km), illuminated fraction, age (days), waxing */
export function sunMoon(jd) {
  const d = jd - 2451545.0, eps = (23.4393 - 3.563e-7 * d) * R;
  const Lp = 218.3164477 + 13.17639648 * d, D = (297.8501921 + 12.19074912 * d) * R, M = (357.5291092 + 0.98560028 * d) * R, Mp = (134.9633964 + 13.06499295 * d) * R, F = (93.2720950 + 13.22935024 * d) * R;
  const lam = (Lp + 6.289 * Math.sin(Mp) + 1.274 * Math.sin(2 * D - Mp) + 0.658 * Math.sin(2 * D) + 0.214 * Math.sin(2 * Mp) - 0.186 * Math.sin(M) - 0.114 * Math.sin(2 * F)) * R;
  const beta = (5.128 * Math.sin(F) + 0.281 * Math.sin(Mp + F) + 0.278 * Math.sin(Mp - F) + 0.173 * Math.sin(2 * D - F)) * R;
  const dist = 385001 - 20905 * Math.cos(Mp) - 3699 * Math.cos(2 * D - Mp) - 2956 * Math.cos(2 * D);
  const lamS = (280.46646 + 0.98564736 * d + 1.914602 * Math.sin(M) + 0.019993 * Math.sin(2 * M)) * R;
  const elong = Math.acos(Math.cos(beta) * Math.cos(lam - lamS)), dl = (((lam - lamS) / R) % 360 + 360) % 360;
  return { sun: eclToEq(lamS, 0, eps), moon: eclToEq(lam, beta, eps), pole: new THREE.Vector3(0, -Math.sin(eps), Math.cos(eps)), dist,
           illum: (1 - Math.cos(elong)) / 2, age: dl / 360 * 29.530589, waxing: dl < 180 };
}
// the bright planets: JPL "Keplerian elements for approximate positions of the major planets" (Standish), table for 1800 - 2050 (J2000 values
// and rates per century: a, e, I, L, long. of perihelion, long. of node), a few arcminutes; magnitude H + 5 log(r d) + a phase term
// (Saturn's H includes an average ring: its disc alone read 0.8 mag too faint at the 2020 conjunction)
const PLANETS = {
  mercury: [[0.38709927, 0.00000037], [0.20563593, 0.00001906], [7.00497902, -0.00594749], [252.25032350, 149472.67411175], [77.45779628, 0.16047689], [48.33076593, -0.12534081], -0.6, 0.038, [0.75, 0.72, 0.68], ["水星", "Mercury"]],
  venus:   [[0.72333566, 0.00000390], [0.00677672, -0.00004107], [3.39467605, -0.00078890], [181.97909950, 58517.81538729], [131.60246718, 0.00268329], [76.67984255, -0.27769418], -4.4, 0.013, [1.0, 0.96, 0.85], ["金星", "Venus"]],
  earth:   [[1.00000261, 0.00000562], [0.01671123, -0.00004392], [-0.00001531, -0.01294668], [100.46457166, 35999.37244981], [102.93768193, 0.32327364], [0, 0]],
  mars:    [[1.52371034, 0.00001847], [0.09339410, 0.00007882], [1.84969142, -0.00813131], [-4.55343205, 19140.30268499], [-23.94362959, 0.44441088], [49.55953891, -0.29257343], -1.5, 0.016, [1.0, 0.55, 0.32], ["火星", "Mars"]],
  jupiter: [[5.20288700, -0.00011607], [0.04838624, -0.00013253], [1.30439695, -0.00183714], [34.39644051, 3034.74612775], [14.72847983, 0.21252668], [100.47390909, 0.20469106], -9.4, 0.005, [1.0, 0.92, 0.80], ["木星", "Jupiter"]],
  saturn:  [[9.53667594, -0.00125060], [0.05386179, -0.00050991], [2.48599187, 0.00193609], [49.95424423, 1222.49362201], [92.59887831, -0.41897216], [113.66242448, -0.28867794], -9.5, 0.04, [1.0, 0.90, 0.70], ["土星", "Saturn"]] };
function helio(el, T) {
  const v = (k) => el[k][0] + el[k][1] * T, a = v(0), e = v(1), I = v(2) * R, L = v(3), w = v(4), O = v(5) * R, om = w * R - O;
  let M = ((L - w) % 360 + 540) % 360 - 180; M *= R; let E = M + e * Math.sin(M);
  for (let i = 0; i < 6; i++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
  const xp = a * (Math.cos(E) - e), yp = a * Math.sqrt(1 - e * e) * Math.sin(E), co = Math.cos(om), so = Math.sin(om), cO = Math.cos(O), sO = Math.sin(O), cI = Math.cos(I), sI = Math.sin(I);
  return new THREE.Vector3((co * cO - so * sO * cI) * xp + (-so * cO - co * sO * cI) * yp, (co * sO + so * cO * cI) * xp + (-so * sO + co * cO * cI) * yp, so * sI * xp + co * sI * yp);
}
/** geocentric equatorial unit vectors and magnitudes of the bright planets at jd */
export function planets(jd) {
  const T = (jd - 2451545.0) / 36525, eps = 23.43928 * R, E = helio(PLANETS.earth, T), out = [];
  for (const [k, el] of Object.entries(PLANETS)) {
    if (k === "earth") continue;
    const P = helio(el, T), g = P.clone().sub(E), r = P.length(), d = g.length(), cosA = (r * r + d * d - E.lengthSq()) / (2 * r * d), alpha = Math.acos(Math.max(-1, Math.min(1, cosA))) / R;
    const eq = new THREE.Vector3(g.x, g.y * Math.cos(eps) - g.z * Math.sin(eps), g.y * Math.sin(eps) + g.z * Math.cos(eps)).normalize();
    out.push({ key: k, name: el[9], eq, mag: el[6] + 5 * Math.log10(r * d) + el[7] * alpha, col: el[8] });
  }
  return out;
}
export function phaseName(age, en) {
  const T = [[1.8, "新月", "new moon"], [6.4, "三日月", "waxing crescent"], [8.4, "上弦の月", "first quarter"], [13.8, "十三夜ごろの月", "waxing gibbous"], [15.8, "満月", "full moon"],
             [21.1, "寝待月ごろの月", "waning gibbous"], [23.1, "下弦の月", "last quarter"], [27.7, "有明の月", "waning crescent"], [99, "新月", "new moon"]];
  const t = T.find(x => age < x[0]); return en ? t[2] : t[1];
}

// the near side of the Moon as a disc (lunar north up, IAU east - Mare Crisium - on the right as seen from the north): highland grey, the maria
// as soft dark patches at their selenographic places, crater speckle, Tycho with its rays.  Drawn here; positions from lunar maps (approx.)
function moonTexture() {
  const N = 512, cv = document.createElement("canvas"); cv.width = cv.height = N; const g = cv.getContext("2d"), c = N / 2, rad = N / 2 - 2;
  let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  g.fillStyle = "rgb(196,193,186)"; g.beginPath(); g.arc(c, c, rad, 0, 6.2832); g.fill(); g.save(); g.beginPath(); g.arc(c, c, rad, 0, 6.2832); g.clip();
  for (let i = 0; i < 2600; i++) { const a = rnd() * 6.2832, r = rad * Math.sqrt(rnd()), s = 1 + 6 * rnd() ** 3; g.fillStyle = `rgba(${rnd() < 0.5 ? "70,68,64" : "235,232,226"},${0.05 + 0.08 * rnd()})`;
    g.beginPath(); g.arc(c + Math.cos(a) * r, c + Math.sin(a) * r, s, 0, 6.2832); g.fill(); }
  const P = (lat, lon) => [c + rad * Math.cos(lat * R) * Math.sin(lon * R), c - rad * Math.sin(lat * R)];
  const MARIA = [[33, -16, 18], [28, 18, 10], [8.5, 31, 11], [17, 59, 7], [-8, 51, 9], [-15, 35, 5], [-21, -17, 10], [-24, -39, 6], [18, -57, 22], [-2, -50, 14],
                 [13, 4, 4.5], [-10, -23, 5], [7, -31, 7], [56, -10, 5], [56, 10, 5], [55, 30, 4], [57, -30, 4], [2, 5, 3]];       // Imbrium, Serenitatis, Tranquillitatis, ...
  for (const [lat, lon, r] of MARIA) for (let k = 0; k < 14; k++) {
    const la = lat + (rnd() - 0.5) * r * 0.9, lo = lon + (rnd() - 0.5) * r * 0.9, [x, y] = P(la, lo), sc = Math.max(0.25, Math.cos(lo * R)), rr = rad * r * R * (0.45 + 0.4 * rnd());
    g.fillStyle = `rgba(88,86,84,${0.16 + 0.1 * rnd()})`; g.beginPath(); g.ellipse(x, y, rr * sc, rr * Math.max(0.3, Math.cos(la * R)), 0, 0, 6.2832); g.fill(); }
  const [tx, ty] = P(-43, -11); for (let k = 0; k < 18; k++) { const a = rnd() * 6.2832, L = rad * (0.15 + 0.35 * rnd()); g.strokeStyle = "rgba(255,253,248,0.10)"; g.lineWidth = 2;
    g.beginPath(); g.moveTo(tx, ty); g.lineTo(tx + Math.cos(a) * L, ty + Math.sin(a) * L); g.stroke(); }
  g.fillStyle = "rgba(255,253,248,0.85)"; g.beginPath(); g.arc(tx, ty, 5, 0, 6.2832); g.fill(); g.restore();
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const bvToRgb = (bv) => {                                            // B-V -> temperature (Ballesteros) -> a blackbody-ish colour, normalised
  const T = 4600 * (1 / (0.92 * bv + 1.7) + 1 / (0.92 * bv + 0.62)), t = T / 100;
  let r = t <= 66 ? 255 : 329.7 * Math.pow(t - 60, -0.1332), gg = t <= 66 ? 99.47 * Math.log(t) - 161.1 : 288.1 * Math.pow(t - 60, -0.0755), b = t >= 66 ? 255 : (t <= 19 ? 0 : 138.5 * Math.log(t - 10) - 305.0);
  const c = [r, gg, b].map(v => Math.min(255, Math.max(0, v)) / 255), m = Math.max(...c); return c.map(v => Math.pow(v / m, 2.2));
};
const IGN = "float ign_(vec2 q) { return fract(52.9829189 * fract(dot(q, vec2(0.06711056, 0.00583715)))); }";

export function starsMaterial() {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uEq: { value: new THREE.Matrix3() }, uLim: { value: 6 }, uNight: { value: 0 }, uPx: { value: 1 }, uTime: { value: 0 } },
    vertexShader: `attribute float mag; attribute vec3 col; uniform mat3 uEq; uniform float uLim, uNight, uPx, uTime; varying vec3 vCol; varying float vA;
      void main() {
        vec3 d = normalize(uEq * position); float s = max(d.y, 0.0);
        float m = mag + 0.28 * (1.0 / max(s, 0.06) - 1.0);                                       /* extinction: 0.28 mag per airmass */
        float vis = smoothstep(uLim + 0.6, uLim - 0.4, m) * uNight * smoothstep(-0.01, 0.03, d.y);
        float f = pow(10.0, -0.4 * (m - 1.0));
        float tw = 1.0 + 0.18 * sin(uTime * (7.0 + mag * 3.1) + position.x * 900.0) * (1.0 - s);  /* a little twinkle low down */
        vCol = col * (0.6 + 3.2 * min(f, 6.0)) * tw; vA = vis;
        gl_PointSize = clamp(1.6 + 2.2 * sqrt(f), 1.6, 7.5) * uPx;
        gl_Position = projectionMatrix * viewMatrix * vec4(cameraPosition + d * 3000.0, 1.0);
        if (vis < 0.003) gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }`,
    fragmentShader: `varying vec3 vCol; varying float vA;
      void main() { vec2 q = gl_PointCoord * 2.0 - 1.0; float r = length(q); float a = (1.0 - smoothstep(0.45, 1.0, r) * 0.85) * step(r, 1.0) * vA; if (a < 0.003) discard; gl_FragColor = vec4(vCol, a); }` });
}
export function milkyWayMaterial() {
  const G = new THREE.Matrix3().set(-0.0548755604, -0.8734370902, -0.4838350155, 0.4941094279, -0.4448296300, 0.7469822445, -0.8676661490, -0.1980763734, 0.4559837762);      // equatorial J2000 -> galactic
  return new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { uEqT: { value: new THREE.Matrix3() }, uGal: { value: G }, uMW: { value: 0 }, uAir: { value: 0 } },
    vertexShader: "varying vec3 vDir; void main() { vDir = position; gl_Position = projectionMatrix * viewMatrix * vec4(cameraPosition + position, 1.0); }",
    fragmentShader: `uniform mat3 uEqT, uGal; uniform float uMW, uAir; varying vec3 vDir;
      float h3(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
      float vn(vec3 q) { vec3 i = floor(q), f = fract(q); f = f * f * (3.0 - 2.0 * f);
        return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
      void main() {
        vec3 d = normalize(vDir); float up = smoothstep(-0.02, 0.10, d.y);
        vec3 g = uGal * (uEqT * d); float b = asin(clamp(g.z, -1.0, 1.0)), cl = g.x / max(length(g.xy), 1e-4);
        float w = 0.11 + 0.07 * (0.5 + 0.5 * cl);                                                /* wider towards the centre */
        float band = exp(-pow(b / w, 2.0)) * (0.45 + 0.55 * (0.5 + 0.5 * cl)) + 0.9 * exp(-(pow(1.0 - cl, 2.0) * 9.0 + b * b * 30.0));      /* the bulge */
        float n = 0.5 * vn(g * 4.0) + 0.3 * vn(g * 11.0) + 0.2 * vn(g * 29.0); n = pow(n, 1.8) * 2.2;                 /* clumps and lanes, not an even band */
        float rift = smoothstep(0.55, 0.95, g.y) * exp(-pow((b - 0.03) / 0.035, 2.0)) * 0.7;           /* the dark rift (Cygnus - Aquila) */
        float mw = band * (0.15 + n) * (1.0 - rift) * (0.75 + 0.5 * vn(g * 2.0));
        vec3 col = vec3(0.86, 0.86, 1.0) * mw * uMW * up + vec3(0.10, 0.14, 0.11) * uAir * pow(1.0 - clamp(d.y, 0.0, 1.0), 6.0) * up;      /* + a faint airglow low down */
        gl_FragColor = vec4(col, 1.0); }` });
}
export function moonMaterial() {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false,
    uniforms: { uMap: { value: moonTexture() }, uC: { value: new THREE.Vector3() }, uR: { value: new THREE.Vector3() }, uU: { value: new THREE.Vector3() }, uV: { value: new THREE.Vector3() },
                uS: { value: 1 }, uSun: { value: new THREE.Vector3() }, uBright: { value: 2.2 }, uNight: { value: 0 }, uTint: { value: new THREE.Color(1, 1, 1) } },
    vertexShader: "uniform vec3 uC, uR, uU; uniform float uS; varying vec2 vXY; void main() { vXY = position.xy; gl_Position = projectionMatrix * viewMatrix * vec4(cameraPosition + uC + (uR * position.x + uU * position.y) * uS, 1.0); }",
    fragmentShader: `uniform sampler2D uMap; uniform vec3 uR, uU, uV, uSun, uTint; uniform float uBright, uNight; varying vec2 vXY;
      void main() {
        float r2 = dot(vXY, vXY); if (r2 > 1.0) discard;
        vec3 n = normalize(uR * vXY.x + uU * vXY.y + uV * sqrt(1.0 - r2));
        float lit = smoothstep(-0.04, 0.06, dot(n, uSun));                                         /* the terminator, from the Sun's direction */
        vec3 alb = texture2D(uMap, vXY * 0.5 + 0.5).rgb; float limb = 0.72 + 0.28 * pow(1.0 - r2, 0.25);
        vec3 col = alb * (lit * limb * uBright * uTint + 0.010 * uNight);                         /* + earthshine on the dark side at night */
        float edge = 1.0 - smoothstep(0.94, 1.0, r2);
        gl_FragColor = vec4(col, edge * max(lit, uNight)); }` });
}

/** The night sky: stars, Milky Way, Moon.  update() each frame with the time and the sun; it returns the Moon's state for the page. */
export class NightSky {
  constructor(starsBuf, site, opts = {}) {
    this.site = site; this.group = new THREE.Group(); this.group.frustumCulled = false;
    const F = new Float32Array(starsBuf), n = F.length / 5, lim = opts.maxMag ?? 6.5; let k = 0; while (k < n && F[k * 5 + 3] <= lim) k++;
    const pos = new Float32Array(k * 3), mag = new Float32Array(k), col = new Float32Array(k * 3);
    for (let i = 0; i < k; i++) { pos.set(F.subarray(i * 5, i * 5 + 3), i * 3); mag[i] = F[i * 5 + 3]; col.set(bvToRgb(F[i * 5 + 4]), i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("mag", new THREE.BufferAttribute(mag, 1)); g.setAttribute("col", new THREE.BufferAttribute(col, 3));
    this.stars = new THREE.Points(g, starsMaterial()); this.stars.frustumCulled = false; this.stars.renderOrder = 3; this.nStars = k;
    this.mw = new THREE.Mesh(new THREE.SphereGeometry(3200, 48, 24), milkyWayMaterial()); this.mw.frustumCulled = false; this.mw.renderOrder = 2;
    this.moon = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), moonMaterial()); this.moon.frustumCulled = false; this.moon.renderOrder = 4;
    // the planets: five more points drawn by the stars' material, their places and magnitudes set every frame
    const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.BufferAttribute(new Float32Array(15), 3)); pg.setAttribute("mag", new THREE.BufferAttribute(new Float32Array(5), 1)); pg.setAttribute("col", new THREE.BufferAttribute(new Float32Array(15), 3));
    this.planets = new THREE.Points(pg, this.stars.material); this.planets.frustumCulled = false; this.planets.renderOrder = 3;
    this.group.add(this.mw, this.stars, this.planets, this.moon); this.moonScale = opts.moonScale ?? 1.5;
    this.M = new THREE.Matrix3(); this.state = {};
  }
  update(jd, sunEl, px, time) {
    const s = this.site, M = this.M.copy(eqToThree(jd, s.lat, s.lon, s.north_deg)), sm = sunMoon(jd);
    const sunDir = sm.sun.clone().applyMatrix3(M).normalize(), geo = sm.moon.clone().applyMatrix3(M).normalize();
    const moonDir = geo.clone().multiplyScalar(sm.dist / 6378.1).sub(new THREE.Vector3(0, 1, 0)).normalize();      // topocentric: the observer is one Earth radius up
    const moonAlt = Math.asin(moonDir.y) / R, pole = sm.pole.clone().applyMatrix3(M).normalize();
    const night = Math.min(1, Math.max(0, (-sunEl - 3) / 9));                                // stars from 3 deg below the horizon, all from 12
    const moonUp = Math.min(1, Math.max(0, (moonAlt + 1) / 8)), moonBright = sm.illum * moonUp;
    const lim = Math.min(6.5, -1 + 7.5 * night) - 2.2 * moonBright * night;                 // a bright Moon washes out the faint stars
    const su = this.stars.material.uniforms; su.uEq.value.copy(M); su.uLim.value = lim; su.uNight.value = night; su.uPx.value = px; su.uTime.value = time;
    const mu = this.mw.material.uniforms; mu.uEqT.value.copy(M).transpose(); mu.uMW.value = 0.018 * Math.max(0, Math.min(1, (lim - 4.5) / 1.5)); mu.uAir.value = 0.03 * night;
    // the Moon: a disc at its place, lunar north towards the ecliptic pole, lit by the Sun; true size x moonScale (0.52 deg is small on screen)
    const mo = this.moon.material.uniforms, dist = 2900, V = moonDir.clone().negate(), U = pole.clone().addScaledVector(moonDir, -pole.dot(moonDir)).normalize(), Rv = new THREE.Vector3().crossVectors(moonDir, U).normalize();
    mo.uC.value.copy(moonDir).multiplyScalar(dist); mo.uR.value.copy(Rv); mo.uU.value.copy(U); mo.uV.value.copy(V); mo.uS.value = dist * Math.tan(0.2591 * R * 384400 / sm.dist) * this.moonScale;
    mo.uSun.value.copy(sunDir); mo.uNight.value = night;
    const ext = Math.min(1, Math.max(0, moonAlt / 12)); mo.uTint.value.setRGB(1, 0.80 + 0.20 * ext, 0.58 + 0.42 * ext); mo.uBright.value = 2.4 * (0.45 + 0.55 * ext);      // low Moon: yellower, dimmer
    this.moon.visible = moonAlt > -1.5; this.stars.visible = night > 0.002; this.mw.visible = night > 0.05;
    const pl = planets(jd), pa = this.planets.geometry.attributes, up = [];
    pl.forEach((p, i) => { pa.position.setXYZ(i, p.eq.x, p.eq.y, p.eq.z); pa.mag.setX(i, p.mag); pa.col.setXYZ(i, ...p.col.map(c => c * c));
      const v = p.eq.clone().applyMatrix3(M); if (v.y > 0.02) up.push({ name: p.name, mag: p.mag, alt: Math.asin(v.y) / R }); });
    pa.position.needsUpdate = pa.mag.needsUpdate = pa.col.needsUpdate = true; this.planets.visible = this.stars.visible;
    Object.assign(this.state, { moonDir, moonAlt, sunDir, illum: sm.illum, age: sm.age, waxing: sm.waxing, moonBright, night, lim, planetsUp: up.sort((a, b) => a.mag - b.mag) });
    return this.state;
  }
}

/** for shader_check.html (this folder) */
export async function shaderCheckList() { return [["stars", () => starsMaterial()], ["milkyway", () => milkyWayMaterial()], ["moon", () => moonMaterial()]]; }
