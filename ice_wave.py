"""2D acoustic wave in an idealized Antarctic ice model with a subglacial lake."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

nx, nz, dx = 301, 201, 10.0          # grid points and spacing (m)
dt, nt, f = 0.001, 1500, 15.0       # time step (s), steps, frequency (Hz)

# Velocity model (m/s): firn, ice, subglacial lake and bedrock
x, z = np.meshgrid(np.arange(nx) * dx, np.arange(nz) * dx)
bed = 1300 + 200 * np.exp(-((x - 1500) / 500) ** 2)   # bedrock depth (m)
v = 3800 - 1800 * np.exp(-z / 40)                     # firn grading into ice
v[(z > 1420) & (z <= bed)] = 1450.0                   # lake water
v[z > bed] = 5200.0                                   # bedrock

# Sponge layer outside the model, to damp reflections at the edges
width = 40
vp = np.pad(v, width, mode="edge")  # padded velocity model
iz, ix = np.indices(vp.shape)
dist = np.minimum.reduce([ix, vp.shape[1] - 1 - ix, iz, vp.shape[0] - 1 - iz])
damp = np.exp(-(0.015 * np.clip(width - dist, 0, None)) ** 2)
inner = (slice(width, width + nz), slice(width, width + nx))
src_row, src_col = width + 10, width + nx // 2   # 100 m depth, centre

def ricker(t):
    a = (np.pi * f * (t - 1.2 / f)) ** 2
    return (1 - 2 * a) * np.exp(-a)

old, p, snapshots = np.zeros_like(vp), np.zeros_like(vp), []
seis = np.zeros((nt, nx))           # receivers at 100 m depth
for it in range(nt):
    lap = np.zeros_like(p)
    lap[1:-1, 1:-1] = (p[2:, 1:-1] + p[:-2, 1:-1] + p[1:-1, 2:]
                       + p[1:-1, :-2] - 4 * p[1:-1, 1:-1]) / dx**2
    new = 2 * p - old + (vp * dt) ** 2 * lap
    new[src_row, src_col] += ricker(it * dt)
    old, p = p * damp, new * damp
    seis[it] = p[src_row, width:width + nx]
    if it % 15 == 0:
        snapshots.append(p[inner].copy())

extent = [0, (nx - 1) * dx, (nz - 1) * dx, 0]
clip = 0.4 * np.abs(snapshots[40]).max()     # color scale
fig, ax = plt.subplots(figsize=(8, 6))
back = ax.imshow(v, cmap="gray_r", extent=extent)
wave = ax.imshow(snapshots[0], cmap="RdBu_r", vmin=-clip, vmax=clip,
                 extent=extent, alpha=0.8)
ax.plot(nx // 2 * dx, 100, "*", ms=14, color="gold", mec="black")
ax.set(xlabel="Distance (m)", ylabel="Depth (m)")

def frame(i):
    wave.set_data(snapshots[i])
    ax.set_title(f"Wave in ice, t = {i * 15 * dt:.2f} s")
    return [wave]

keys = [Patch(facecolor=0.8 * np.array(wave.cmap(0.5)) + 0.2 * np.array(back.cmap(back.norm(c))), edgecolor="black", label=name)
        for name, c in [("Lake", 1450), ("Ice", 3800), ("Bedrock", 5200)]]
keys.append(Line2D([], [], marker="*", ls="", ms=12, color="gold",
                   mec="black", label="Source"))
fig.legend(handles=keys, loc="lower center", ncol=4, frameon=False)
frame(52)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig("ice_wave.png", dpi=100)
FuncAnimation(fig, frame, frames=len(snapshots)).save(
    "ice_wave.gif", writer=PillowWriter(fps=12), dpi=80)
plt.close(fig)

# Seismogram (shot gather) with theoretical arrival times
offset = np.arange(nx) * dx - nx // 2 * dx
t0, v1, h = 1.2 / f, 3800.0, 1325.0    # delay, ice velocity, lake below source
direct = t0 + np.abs(offset) / v1
reflect = t0 + np.sqrt(offset**2 + (2 * h) ** 2) / v1

lim = np.percentile(np.abs(seis), 97)
fig, ax = plt.subplots(figsize=(7, 7))
ax.imshow(seis, cmap="gray", vmin=-lim, vmax=lim, aspect="auto",
          extent=[offset[0], offset[-1], (nt - 1) * dt, 0])
ax.plot(offset, direct, "--", color="orange", label="Direct wave (theory)")
ax.plot(offset, np.where(np.abs(offset) <= 700, reflect, np.nan), "--", color="cyan", label="Lake surface (theory)")
ax.set(title="Synthetic seismogram over a subglacial lake", xlabel="Offset (m)", ylabel="Time (s)",
       ylim=((nt - 1) * dt, 0))
fig.legend(loc="lower center", ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig("seismogram.png", dpi=120)
plt.close(fig)

try:
    from IPython import get_ipython
    from IPython.display import Image, display
    if get_ipython():
        display(Image(filename="ice_wave.gif"))
        display(Image(filename="seismogram.png"))
except ImportError:
    pass
