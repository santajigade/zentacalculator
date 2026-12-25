// Statistics of a list of numbers, exposed to equations as data_* variables.
export function parseList(text: string): number[] {
  return (text.match(/-?\d*\.?\d+(?:[eE][-+]?\d+)?/g) ?? []).map(Number).filter(Number.isFinite);
}

// The sorted list of the latest listStats call, read by the pctl / prank / below functions of expr.ts.
export const SORTED: { s: number[]; x: number[] } = { s: [], x: [] }; // s sorted, x in the order pasted

// p-th quantile (p as a fraction) by Hyndman and Fan method 6 (NIST, Excel PERCENTILE.EXC, clamped) or 7 (Excel PERCENTILE.INC, R default)
export function quantile(s: number[], p: number, m: number): number {
  const n = s.length;
  if (!n) return NaN;
  if (n === 1) return s[0];
  let h = Math.round(m) === 6 ? (n + 1) * p : (n - 1) * p + 1; // 1-based position
  h = Math.min(n, Math.max(1, h));
  const k = Math.floor(h), d = h - k;
  return k >= n ? s[n - 1] : s[k - 1] + d * (s[k] - s[k - 1]);
}

// Inverse of quantile: the fraction p at which value x sits (ties take the middle of their run)
export function rankOf(s: number[], x: number, m: number): number {
  const n = s.length;
  if (n < 2) return NaN;
  let h: number;
  if (x <= s[0]) h = 1;
  else if (x >= s[n - 1]) h = n;
  else {
    let lo = 0; while (s[lo + 1] <= x) lo++; // s[lo] <= x < s[lo + 1]
    if (s[lo] === x) { let a = lo; while (a > 0 && s[a - 1] === x) a--; h = (a + lo) / 2 + 1; }
    else h = lo + 1 + (x - s[lo]) / (s[lo + 1] - s[lo]);
  }
  return Math.round(m) === 6 ? h / (n + 1) : (h - 1) / (n - 1);
}

// Moving averages of the last k values of the list in pasted order (k rounded; NaN when k < 1 or k > n)
export function movingAvg(x: number[], k: number, kind: 's' | 'w' | 'e'): number {
  k = Math.round(k); const n = x.length;
  if (!(k >= 1) || k > n) return NaN;
  if (kind === 's') return x.slice(n - k).reduce((a, b) => a + b, 0) / k;
  if (kind === 'w') { let s = 0; for (let i = 0; i < k; i++) s += (i + 1) * x[n - k + i]; return s / (k * (k + 1) / 2); }
  // EMA seeded with the SMA of the first k values, then e = a x + (1 - a) e with a = 2 / (k + 1)
  const a = 2 / (k + 1); let e = x.slice(0, k).reduce((p, b) => p + b, 0) / k;
  for (let i = k; i < n; i++) e = a * x[i] + (1 - a) * e;
  return e;
}

export function listStats(xs: number[]): Record<string, number> {
  const n = xs.length;
  if (!n) return {};
  const s = [...xs].sort((a, b) => a - b);
  SORTED.s = s; SORTED.x = xs;
  const sum = xs.reduce((a, b) => a + b, 0);
  const mean = sum / n;
  const ss = xs.reduce((a, x) => a + (x - mean) ** 2, 0);
  const q = (p: number) => { // linear interpolation (same as Excel QUARTILE.INC)
    const i = (n - 1) * p, lo = Math.floor(i), hi = Math.ceil(i);
    return s[lo] + (s[hi] - s[lo]) * (i - lo);
  };
  const counts = new Map<number, number>();
  for (const x of xs) counts.set(x, (counts.get(x) ?? 0) + 1);
  const top = Math.max(...counts.values());
  const mode = [...counts].filter(([, c]) => c === top).map(([v]) => v).sort((a, b) => a - b)[0];
  const out: Record<string, number> = {
    data_n: n, data_sum: sum, data_mean: mean, data_median: q(0.5),
    data_min: s[0], data_max: s[n - 1], data_range: s[n - 1] - s[0],
    data_q1: q(0.25), data_q3: q(0.75),
    data_varp: ss / n, data_sdp: Math.sqrt(ss / n),
    data_sumsq: xs.reduce((a, x) => a + x * x, 0),
    data_key: s.reduce((a, x, i) => a + x * (i + 1.618), 0), // changes whenever the sorted list changes, so results recompute
    data_okey: xs.reduce((a, x, i) => a + x * (i + 1.618), 0), // the same for the pasted order (moving averages)
    data_last: xs[n - 1],
  };
  if (n > 1) { out.data_var = ss / (n - 1); out.data_sd = Math.sqrt(ss / (n - 1)); }
  out.data_mad = xs.reduce((a, x) => a + Math.abs(x - mean), 0) / n; // mean absolute deviation about the mean (Excel AVEDEV)
  { const med = out.data_median, d = xs.map((x) => Math.abs(x - med)).sort((a, b) => a - b), j = (n - 1) * 0.5;
    out.data_medad = d[Math.floor(j)] + (d[Math.ceil(j)] - d[Math.floor(j)]) * (j - Math.floor(j)); } // median absolute deviation about the median
  out.data_mode = mode; out.data_modecount = top;
  { // GCF and LCM of the whole list as whole numbers (values rounded, signs dropped; LCM NaN past 2^53 where doubles lose exactness)
    const g2 = (a: number, b: number) => { while (b) [a, b] = [b, a % b]; return a; };
    const ints = xs.map((x) => Math.abs(Math.round(x)));
    let g = 0, l = 1;
    for (const v of ints) { g = g2(g, v); l = v === 0 || l === 0 ? 0 : l / g2(l, v) * v; }
    out.data_gcd = g; out.data_lcm = l > Number.MAX_SAFE_INTEGER ? NaN : l;
    out.data_prod = ints.reduce((a, b) => a * b, 1);
  }
  if (xs.every((x) => x > 0)) out.data_gmean = Math.exp(xs.reduce((a, x) => a + Math.log(x), 0) / n);
  Object.assign(out, pairStats(xs));
  return out;
}

// Ranks 1..n, ties share their average rank
function ranks(v: number[]): number[] {
  const idx = v.map((_, i) => i).sort((a, b) => v[a] - v[b]), out = new Array<number>(v.length);
  for (let i = 0; i < idx.length;) {
    let j = i; while (j + 1 < idx.length && v[idx[j + 1]] === v[idx[i]]) j++;
    for (let k = i; k <= j; k++) out[idx[k]] = (i + j) / 2 + 1;
    i = j + 1;
  }
  return out;
}
function sums(x: number[], y: number[]) {
  const n = x.length, mx = x.reduce((a, b) => a + b, 0) / n, my = y.reduce((a, b) => a + b, 0) / n;
  let sxx = 0, syy = 0, sxy = 0;
  for (let i = 0; i < n; i++) { sxx += (x[i] - mx) ** 2; syy += (y[i] - my) ** 2; sxy += (x[i] - mx) * (y[i] - my); }
  return { mx, my, sxx, syy, sxy };
}
const corr = (s: { sxx: number; syy: number; sxy: number }) => Math.max(-1, Math.min(1, s.sxy / Math.sqrt(s.sxx * s.syy)));

// The list read as x, y, x, y ... (two pasted columns). Only defined for an even count of at least 3 pairs.
export function pairStats(xs: number[]): Record<string, number> {
  const n = xs.length / 2;
  if (!Number.isInteger(n) || n < 3) return {};
  const x = xs.filter((_, i) => i % 2 === 0), y = xs.filter((_, i) => i % 2 === 1);
  const s = sums(x, y), out: Record<string, number> = { data_pairs: n, data_cov: s.sxy / (n - 1),
    data_xbar: s.mx, data_ybar: s.my, data_sxx: s.sxx, data_syy: s.syy, data_sxy: s.sxy, data_xmin: Math.min(...x), data_xmax: Math.max(...x) };
  if (s.sxx > 0) { out.data_slope = s.sxy / s.sxx; out.data_icept = s.my - out.data_slope * s.mx; }
  if (s.sxx > 0 && s.syy > 0) { out.data_r = corr(s); out.data_rho = corr(sums(ranks(x), ranks(y))); }
  return out;
}
