"""Source-attributed preliminary historical keywords, not placement readings."""
SOURCE = ("Max and Augusta Foss Heindel, The Message of the Stars, 3rd ed. "
          "(1918), ch. VI, The Intrinsic Nature of the Planets. "
          "https://en.wikisource.org/wiki/The_Message_of_the_Stars/Chapter_6")
# Editorial paraphrases of the verified chapter VI keyword table.
THEMES = {
    "Sun": "Vitality and life force.",
    "Venus": "Connection and union.",
    "Mercury": "Reasoning.",
    "Moon": "Fertility and generative symbolism.",
    "Saturn": "Obstacles and restriction.",
    "Jupiter": "Idealism.",
    "Mars": "Active, dynamic energy.",
    "Uranus": "Altruism.",
}
def report(chart):
    lines = ["Historical symbolic themes (not scientific predictions).",
             "Preliminary coverage: planet keywords only; no placement-specific readings.", ""]
    for p in chart.planets:
        if p.name in THEMES:
            lines.append(f"{p.name} in {p.sign}: {THEMES[p.name]} [1]")
        else:
            lines.append(f"{p.name} in {p.sign}: no reviewed interpretation yet.")
    return "\n".join(lines + ["", "[1] " + SOURCE,
         "Editorial paraphrases of a 1918 U.S. public-domain edition."])
