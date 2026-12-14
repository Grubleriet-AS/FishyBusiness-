// gopFrac (core/10-gear.js): how far the gear work has come, 0 to 1, for the status strip's progress bar (Discord 14.12.2026)
export default function (t){
  const f = t.K.gopFrac;
  t.eq(f(null), 0, 'no work: 0');
  t.eq(f({n:0, done:0}), 0, 'an empty string: 0, not NaN');
  t.eq(f({n:4, done:0, prog:0}), 0, 'just started: 0');
  t.near(f({n:4, done:1, prog:0.5}), 0.375, 1e-9, 'one tub out and half the next: 3/8');
  t.eq(f({n:3, done:3, prog:0.2}), 1, 'never past the whole string');
  t.near(f({n:3, done:1, prog:NaN}), 1 / 3, 1e-9, 'a broken share of the tub counts as none, never NaN');
  t.eq(f({n:3, done:Infinity}), 0, 'a broken count: 0, never NaN');
  t.near(f({n:20, done:5}), 0.25, 1e-9, 'pots without a share under way: 5/20');
}
