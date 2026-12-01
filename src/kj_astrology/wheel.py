"""Matplotlib chart wheel, independent of desktop GUI."""
import math
from .calculation import SIGNS, distance

GLYPHS = dict(zip(SIGNS, "♈♉♊♋♌♍♎♏♐♑♒♓"))
PLANET_GLYPHS = dict(zip(("Sun","Moon","Mercury","Venus","Mars","Jupiter","Saturn","Uranus","Neptune","Pluto"),
                        "☉☽☿♀♂♃♄♅♆♇"))
COLORS = {"Conjunction":"#8b6c35","Sextile":"#357c80","Square":"#b84747",
          "Trine":"#357c80","Opposition":"#b84747"}

def draw_wheel(figure, chart):
    figure.clear()
    ax = figure.add_subplot(111, projection="polar")
    ax.set_theta_offset(math.pi)
    ax.set_theta_direction(1)
    ax.set_ylim(0, 1.14)
    ax.set_axis_off()
    def angle(lon):
        return math.radians((lon - chart.ascendant) % 360)
    theta = [i * math.pi / 180 for i in range(361)]
    for r in (.45, .76, .9, 1.03):
        ax.plot(theta, [r]*len(theta), color="#697586", lw=.8)
    for i, sign in enumerate(SIGNS):
        t = angle(i*30)
        ax.plot([t,t],[.9,1.03],color="#697586",lw=.9)
        ax.text(angle(i*30+15), .965, GLYPHS[sign], ha="center", va="center", fontsize=15)
    for i, cusp in enumerate(chart.cusps):
        t = angle(cusp)
        ax.plot([t,t],[.45,.9],color="#9ca3af",lw=.7)
        span = (chart.cusps[(i+1)%12]-cusp)%360
        ax.text(angle(cusp+span/2), .81, str(i+1),ha="center",va="center",fontsize=9)
    positions = {p.name:p for p in chart.planets}
    for aspect in chart.aspects:
        a,b = (angle(positions[n].longitude) for n in (aspect.first,aspect.second))
        ax.plot([a,b],[.44,.44],color=COLORS[aspect.kind],alpha=.65,lw=.9)
    lanes = []
    for p in sorted(chart.planets,key=lambda p:p.longitude):
        lane = next((i for i, entries in enumerate(lanes)
                     if all(distance(p.longitude,x) >= 15 for x in entries)),len(lanes))
        if lane == len(lanes):
            lanes.append([])
        lanes[lane].append(p.longitude)
        t = angle(p.longitude)
        r = max(.51,.73-.065*lane)
        ax.plot([t,t],[r+.025,.76],color="#64748b",lw=.6)
        ax.text(t,r,PLANET_GLYPHS[p.name],ha="center",va="center",fontsize=13)
    ax.text(angle(chart.ascendant),1.10,"ASC",ha="center",va="center",fontsize=9)
    ax.text(angle(chart.mc),1.10,"MC",ha="center",va="center",fontsize=9)
    figure.suptitle(f"{chart.name or 'Natal chart'} · {chart.system}\n{chart.utc:%Y-%m-%d %H:%M UTC}",fontsize=12)
    return ax
