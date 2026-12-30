import csv, json, numpy as np
from numpy.fft import fft, fftfreq
# phase10_units_audit.py -- Kanopi, 2026-12-17
# Reproducible adjudication of the 0.107 spectral claim and the 61.6-vs-9.35 spacing dispute.
# Read-only against the project tree; writes nothing.
# Run from the ModularResonance-AI root:
#   /opt/homebrew/bin/python3 Phase10_DualStrandToZeta/python_code/phase10_units_audit.py

ROOT = '.'
TRAJ = 'Phase9_DualStrandResonance/DSR_Phase9/trajectory_data/traj_vmPhase9.csv'
SPEC = 'Phase10_DualStrandToZeta/python_code/spectral_analysis_results.json'
BND  = 'Phase10_DualStrandToZeta/python_code/boundedness_results.json'
SEED = 20261217

rows = []
with open(TRAJ) as f:
    for r in csv.DictReader(f):
        x, y = r.get('x', ''), r.get('y', '')
        if x and y:
            rows.append((float(x), float(y)))
A = np.array(rows); xs, ys = A[:, 0], A[:, 1]
N = len(ys); ymax = ys.max()

d = json.load(open(SPEC))
k_spec, Amp, phase = d['k_fitted'], d['A'], d['phase']
manifold = np.abs(Amp * np.cos(k_spec * ys / ymax + phase))
resid = np.abs(xs - 0.5) - manifold

print('== 1. the 0.107 is a BIN INDEX, not a y-domain frequency ==')
f0 = 0.10735586481113318
print('   n rows                :', N)
print('   f0 * N                :', f0 * N, '  <- integer bin')
print('   2*pi/y_max (target)   : %.10f' % (2*np.pi/ymax))
print('   relative gap          : %.4f%%' % (abs(f0 - 2*np.pi/ymax)/(2*np.pi/ymax)*100))

print('== 2. the y-domain transform, done in the units the target lives in ==')
order = np.argsort(ys)
dy = float(np.diff(ys[order]).mean())
m_pipe = np.abs(fft(resid))[:N//2]
f_pipe = fftfreq(N, d=1.0)
m_y = np.abs(fft(resid[order]))[:N//2]
f_y = fftfreq(N, d=dy)
i = int(np.argmin(np.abs(f_y - f0)))
print('   mean dy (sorted)      : %.10f' % dy)
print('   pipeline  bin54 axis  : %.10f  mag %.4f' % (54/N, m_pipe[54]))
print('   y-domain nearest axis : %.10f  mag %.4f' % (f_y[i], m_y[i]))
print('   y-domain top peak     : %.10f  mag %.4f' % (f_y[int(np.argmax(m_y))], m_y.max()))
print('   y-domain mag interp at f0 = %.4f' % float(np.interp(f0, f_y[:N//2], m_y[:N//2])))

print('== 3. shuffled-y null (the test neither prior audit ran) ==')
rng = np.random.default_rng(SEED)
base = float(m_pipe[54])
vals = np.array([float(np.abs(fft(resid[rng.permutation(N)]))[54]) for _ in range(200)])
print('   baseline bin54 mag    : %.4f' % base)
print('   null mean / sd        : %.4f / %.4f' % (vals.mean(), vals.std()))
print('   z vs null             : %.3f' % ((base - vals.mean())/vals.std()))
print('   p(perm >= baseline)   : %.4f' % float((vals >= base).mean()))
hits = 0
for _ in range(50):
    mm = np.abs(fft(resid[rng.permutation(N)]))[:N//2]
    if abs(f_y[int(np.argmax(mm))] - f0) < 0.005:
        hits += 1
print('   shuffled top-peak within 0.005 of f0 : %d of 50' % hits)

print('== 4. the k values are ONE FIT IN TWO UNITS ==')
k_ms = json.load(open(BND))['manifold_fit']['k']
print('   k_multistart (per normalised axis) : %.10f' % k_ms)
print('   k_spectral   (per unit y)          : %.10f' % k_spec)
print('   k_multistart * y_max                : %.10f' % (k_ms*ymax))
print('   ratio k_spectral/k_multistart      : %.6f   (y_max = %.6f)' % (k_spec/k_ms, ymax))

print('== 5. the two predictions, recomputed ==')
print('   Pred A from k_multistart : %.4f' % (np.pi/(2*k_ms)))
print('   Pred A from k_spectral   : %.4f  <- the SAME fit' % (np.pi/(2*k_spec)))
print('   Pred B 1/f0 (exact)      : %.4f' % (1/f0))
print('   Pred B 1/0.107 (comment) : %.4f' % (1/0.107))
zs = json.load(open('Phase10_DualStrandToZeta/python_code/zero_spacing_results.json'))
c = zs['combined_crossings']
print('   empirical mean spacing   : %.6f   median %.6f' % (c['mean_spacing'], c['median_spacing']))
print('   preferred_model          :', zs['pair_correlation_comparison']['preferred_model'])
