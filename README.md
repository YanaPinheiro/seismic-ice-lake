# 🧊 Seismic Waves in Antarctic Ice: Finding a Subglacial Lake

A seismic wave travelling through an idealized ice sheet with a lake hidden at its base, simulated in Python.

![Wave animation](ice_wave.gif)

The gold star is the source. Darker gray means a faster material. Red is positive pressure and blue is negative.

## 📡 Theory, step by step

**Why ice?** Water can exist under thick ice. We cannot see it, but a seismic "echo" can reveal it.

**The idea:** make a small shake near the surface, then listen. The wave travels down through the ice and bounces at the bottom. The echo tells us two things:

- **when** it arrives tells us how deep the bottom is;
- **its sign and strength** tell us what is down there.

**The model, from top to bottom:**

| Material | P-wave velocity used | What it is |
|---|---|---|
| Firn | 2000 m/s, increasing with depth | old snow not yet compacted into ice |
| Ice | 3800 m/s | glacial ice |
| Lake | 1450 m/s | liquid water, up to about 80 m thick |
| Bedrock | 5200 m/s | rock below |

These are round, illustrative values, not measurements from a specific site.

## 🧮 The math, made friendly

### 1. Wave equation

$$\frac{\partial^2 p}{\partial t^2} = v^2 \left(\frac{\partial^2 p}{\partial x^2} + \frac{\partial^2 p}{\partial z^2}\right) + s$$

**In plain words:** *how fast the pressure accelerates depends on how different a point is from its neighbors, times the velocity squared, plus the source.*

| Term | Meaning |
|---|---|
| $p$ | pressure (relative units) |
| $t$, $x$, $z$ | time, horizontal distance, depth |
| $v$ | velocity of the material |
| $s$ | the source |

### 2. Finite differences: a movie, frame by frame

$$p^{n+1} = 2p^{n} - p^{n-1} + \left(\frac{v\,\Delta t}{h}\right)^2 L^{n} + s^{n}$$

The next frame comes from the current frame ($p^{n}$), the previous one ($p^{n-1}$), the difference from the four neighbors ($L^{n}$) and the source. Squares have $h$ = 10 m and each step is $\Delta t$ = 1 ms.

**Stability:** $C = v_{max}\Delta t / h = 5200 \times 0.001 / 10 = 0.52$, below the 2D limit of about 0.71 ✅

### 3. The source: a Ricker pulse

$$r(t) = (1 - 2a)\,e^{-a}, \qquad a = \pi^2 f^2 (t - t_0)^2$$

A short "tap" with peak frequency $f$ = 15 Hz, delayed by $t_0 = 1.2/f$ = 0.08 s.

### 4. Why water flips the echo

The reflection depends on the **acoustic impedance** $Z = \rho V$ (density times velocity). At normal incidence:

$$R = \frac{Z_2 - Z_1}{Z_2 + Z_1}$$

where 1 is the material above and 2 the material below. **This simulation assumes constant density**, so it uses only velocities:

| Ice on top of | $R$ in this model | Echo |
|---|---|---|
| Water | $(1450-3800)/5250 \approx -0.45$ | strong, **inverted** |
| Bedrock | $(5200-3800)/9000 \approx +0.16$ | weaker, same sign |

A strong inverted echo from the base of the ice is a classic clue for water. Real interpretation also needs density, amplitude calibration and attenuation.

## 📈 Seismogram

![Synthetic seismogram](seismogram.png)

Receivers every 10 m at 100 m depth. Each column is one receiver and time runs downwards. The dashed lines are theory:

$$t_{direct} = t_0 + \frac{|X|}{v}, \qquad t_{lake} = t_0 + \frac{\sqrt{X^2 + (2H)^2}}{v}$$

$X$ is the source-receiver distance, $H$ = 1325 m the depth of the lake below the source and $v$ = 3800 m/s.

**Example:** right below the source, the echo travels 2650 m and arrives at $0.08 + 2650/3800 \approx 0.78$ s. In the gray image it starts with a **dark** band, while the direct wave has a bright center: that is the polarity flip.

Later events include energy from the lake bottom, multiples and scattering from the bed.

## 🥶 Why is modeling ice difficult?

Ice looks simple and uniform, but it is not.

| Challenge | Why it matters | In this model |
|---|---|---|
| **Firn** | Velocity rises quickly in the top layers, so waves bend and bounce in complex ways | a simple smooth curve |
| **Temperature** | Seismic velocity in ice changes with temperature, which varies with depth | one constant velocity |
| **Anisotropy** | Ice crystals can line up, so velocity depends on the wave direction | ignored |
| **Attenuation** | The wave loses energy along the way, and how much is often poorly known | ignored |
| **Shear waves** | Ice is solid and carries S waves too; water does not | only P waves |
| **The bed** | Rough rock, soft sediment and water can be mixed together | a smooth invented shape |
| **Thin water layers** | A layer much thinner than the wavelength is hard to resolve | a thick lake |
| **Field data** | Surveys in Antarctica are remote and costly, and snow can weaken the source and add noise | no real data |

**A quick sense of scale:** in ice, the wavelength is $\lambda = v/f = 3800/15 \approx 253$ m. Details much smaller than about a quarter of a wavelength are hard to separate.

So this project shows the **basic physics**, not a realistic glacier.

## ▶️ How to run

    pip install numpy matplotlib pillow
    python ice_wave.py

It also runs in Google Colab.

## ⚠️ Limitations

Acoustic only (no shear waves), constant density, no attenuation, no free surface, no ice anisotropy. The lake shape is invented for study.

## 📚 References

**Ice and subglacial lakes**

- Holland, C. W., & Anandakrishnan, S. (2009). Subglacial seismic reflection strategies when source amplitude and medium attenuation are poorly known. *Journal of Glaciology*, 55(193), 931–937. https://doi.org/10.3189/002214309790152528
- Kapitsa, A. P., Ridley, J. K., Robin, G. de Q., Siegert, M. J., & Zotikov, I. A. (1996). A large deep freshwater lake beneath the ice of central East Antarctica. *Nature*, 381, 684–686. https://doi.org/10.1038/381684a0
- Kohnen, H. (1974). The temperature dependence of seismic waves in ice. *Journal of Glaciology*, 13(67), 144–147. https://doi.org/10.3189/S0022143000023467
- Zechmann, J. M., et al. (2018). Active seismic studies in valley glacier settings: strategies and limitations. *Journal of Glaciology*, 64(247), 796–810. https://doi.org/10.1017/jog.2018.69

**Numerical methods**

- Alford, R. M., Kelly, K. R., & Boore, D. M. (1974). Accuracy of finite-difference modeling of the acoustic wave equation. *Geophysics*, 39(6), 834–842. https://doi.org/10.1190/1.1440470
- Cerjan, C., Kosloff, D., Kosloff, R., & Reshef, M. (1985). A nonreflecting boundary condition for discrete acoustic and elastic wave equations. *Geophysics*, 50(4), 705–708. https://doi.org/10.1190/1.1441945
- Courant, R., Friedrichs, K., & Lewy, H. (1967). On the partial difference equations of mathematical physics. *IBM Journal of Research and Development*, 11(2), 215–234. https://doi.org/10.1147/rd.112.0215
- Ricker, N. (1953). The form and laws of propagation of seismic wavelets. *Geophysics*, 18(1), 10–40. https://doi.org/10.1190/1.1437843

## 💡 A note

This project was made as a study exercise in seismic modeling of glaciers. It can be improved, and suggestions are welcome!
