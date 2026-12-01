from datetime import datetime, timezone
import pytest
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from kj_astrology.calculation import calculate, distance, house_of, Position, find_aspects
from kj_astrology.wheel import draw_wheel
from kj_astrology.interpretations import report

def test_wrap():
    assert distance(359, 1) == 2
    assert find_aspects((Position("a",359,0),Position("b",1,0)))[0].kind == "Conjunction"

def test_houses():
    cusps = tuple((350+i*30)%360 for i in range(12))
    assert house_of(0,cusps) == 1
    assert house_of(20,cusps) == 2

def test_natal_and_render(tmp_path):
    c = calculate("Example",datetime(2000,1,1,12,tzinfo=timezone.utc),40,-74)
    assert len(c.planets) == 10
    assert len(c.cusps) == 12
    assert 279 < c.planets[0].longitude < 282
    assert all(1 <= house_of(p.longitude,c.cusps) <= 12 for p in c.planets)
    f = Figure()
    FigureCanvasAgg(f)
    draw_wheel(f,c)
    p = tmp_path/"chart.png"
    f.savefig(p)
    assert p.stat().st_size > 1000
    assert "1918" in report(c)
    assert "no reviewed interpretation" in report(c)

def test_naive_rejected():
    with pytest.raises(ValueError):
        calculate("Example",datetime(2000,1,1),0,0)
