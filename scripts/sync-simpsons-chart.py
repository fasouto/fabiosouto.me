"""Copy the Simpsons network chart from the charts project into the blog.

    python3 scripts/sync-simpsons-chart.py [RUN_DIR]

Writes src/components/simpsons/network.js (chart.js as a module that mounts on page load and
cleans up on page swap, recoloured for the blog) and network-data.json (the DATA in chart.html).
The article text is not copied: it lives in src/content/articles/simpsons-springfield.mdx.
Every replacement must match exactly once, so a change upstream fails loudly instead of silently.
The default RUN_DIR is the latest run; pass another to copy that one.
"""
import json
import sys
from pathlib import Path

RUN = Path(sys.argv[1] if len(sys.argv) > 1 else "/Users/fabio/projects_work/agents/charts/runs/20261216-simpsons-network-fine")
OUT = Path(__file__).resolve().parent.parent / "src" / "components" / "simpsons"

src = (RUN / "chart.js").read_text(encoding="utf-8")


def sub(old, new, count=1):
    global src
    n = src.count(old)
    assert n == count, f"expected {count} of {old[:70]!r}, found {n}"
    src = src.replace(old, new)


# the blog's terracotta, ink and neutral in place of the chart's own
sub('2:"#a63d2f"', '2:"#b85c38"')
sub('"#221c18"', '"#1a1a1a"')
sub('"#cfc5b0"', '"#d9d2c5"')
# names are measured in the page's own font before they are placed, instead of estimated from their length.
# A name uses the labels' styles and a circle name its own, so each has its own hidden ruler
sub('gCirc = svg.append("g");\n',
    'gCirc = svg.append("g");\n'
    'const rulers = svg.append("g").attr("visibility","hidden").attr("aria-hidden","true"), nameRuler = rulers.append("g").attr("class","labels").append("text"), circleRuler = rulers.append("text").attr("class","circle-label");\n'
    'const measure = (ruler, text, cls) => { if (cls !== undefined) ruler.attr("class", cls); return ruler.text(text).node().getComputedTextLength(); };\n')
sub("const w = SHORT[g].length*8.4/2", "const w = measure(circleRuler, SHORT[g])/2 + 3")
sub("const textW = (d, major) => pretty(d.id).length * (major ? 8.2 : 6.9) * (TALL ? 1.07 : 1);",
    'const textW = (d, major) => measure(nameRuler, pretty(d.id), major ? "major" : "") + 3;')
sub("const label = gLabel.selectAll", "rulers.remove();\nconst label = gLabel.selectAll")

# the first figure on the page is not necessarily the chart's
sub('const svg = d3.select("#chart")', 'const figEl = document.getElementById("chart").closest("figure");\nconst svg = d3.select("#chart")')
sub('document.querySelector("figure").getBoundingClientRect()', "figEl.getBoundingClientRect()", 3)
sub('fig = document.querySelector("figure"), stage', "fig = figEl, stage")
# "Show season 8" in the text scrolls to the chart. On a desk the controls are pinned inside the chart's section, so
# below the chart they sit at its foot and scrolling to them lands past the chart: scroll to the status line, or the
# chart when the line is empty, just under the pinned controls instead
sub('document.querySelector(".player").scrollIntoView({behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block:"start"})', "toChart()", 2)
sub('const figEl = document.getElementById("chart").closest("figure");\n',
    'const figEl = document.getElementById("chart").closest("figure");\n'
    'const toChart = () => { const behavior = matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", pinned = document.querySelector(".snet-controls");\n'
    '  if (!pinned) { document.querySelector(".player").scrollIntoView({behavior, block:"start"}); return; }\n'
    '  const target = [document.getElementById("status"), figEl].find(el => el && el.offsetHeight);\n'
    '  scrollTo({top: target.getBoundingClientRect().top + scrollY - pinned.offsetHeight - 12, behavior}); };\n')

# listeners on window, document and media queries end with the page
sub("if (mq.matches !== TALL) location.reload(); }, 600); }); }",
    'if (mq.matches !== TALL) location.reload(); }, 600); }, {signal}); signal.addEventListener("abort", ()=>clearTimeout(t)); }')
sub('tip.style("opacity",0); } });\n', 'tip.style("opacity",0); } }, {signal});\n')
sub("setTimeout(drawDuo, 120); }); }", "setTimeout(drawDuo, 120); }, {signal}); }")

# with all seasons shown the status line stays empty (and hidden): the intro above the chart already says it
sub('statusEl.textContent = !view ? `Outside the family, the character who shares a scene with the most others is, season by season, ${list(town.slice(0,3).map((n,i)=>`${pretty(n.id)} in ${n.led}${i ? "" : " seasons"}`))}.`',
    'statusEl.textContent = !view ? ""')

# "all the other characters" instead of "49 of the 49", in the tooltip, the labels for screen readers and the status line
sub("const others = nodes.length-1;", "const others = nodes.length-1;\nconst ofAll = k => k===others ? 'all the' : `${k} of the ${others}`;")
sub("Shares a scene with ${d.everMet} of the ${others} other characters", "Shares a scene with ${ofAll(d.everMet)} other characters")
sub("Shares a scene with ${n} of the ${others} other characters", "Shares a scene with ${ofAll(n)} other characters")
sub("shares a scene with ${d.deg} of the ${others} other characters${scopeText()}", "shares a scene with ${ofAll(d.deg)} other characters${scopeText()}")
sub("${best} of the ${others} others, more than anyone else.", "${ofAll(best)} others, more than anyone else.")
sub("${best} of ${others}.`", "${best===others ? 'all of them' : `${best} of ${others}`}.`")

# the readout says "All seasons": the timeline below it already counts them
sub('if (i===null) return `All ${SEASONS.length} seasons`;', 'if (i===null) return "All seasons";')

# a shorter status line: the readout above the timeline already names the season and episode, so the line keeps only
# an episode's title, and "the most characters" replaces "more characters than anyone else"
sub('const scope = season ? `In season ${season}` : uptoSeason ? `Up to the end of season ${uptoSeason}` : upto!==null ? `Up to ${epName(upto)}, "${EPISODES[upto][2]}"`\n'
    '    : epAlone!==null ? `In ${epName(epAlone)}, "${EPISODES[epAlone][2]}"` : "";',
    'const scope = season || uptoSeason ? "" : upto!==null ? `Up to "${EPISODES[upto][2]}", ` : epAlone!==null ? `In "${EPISODES[epAlone][2]}", ` : "";\n'
    '  const say = text => scope ? scope + text : text[0].toUpperCase() + text.slice(1);')
sub('`${scope}, none of these characters has shared a scene yet.`', 'say("none of these characters has shared a scene yet.")')
sub('`${scope}, ${lead.length} characters outside the family share a scene with ${ofAll(best)} others, more than anyone else.`',
    'say(best===others ? `${lead.length} characters outside the family share a scene with all the others.` : `${lead.length} characters outside the family tie for the most, ${best} of ${others}.`)')
sub("`${scope}, ${list(lead.map(n=>pretty(n.id)))} ${lead.length>1?\"share\":\"shares\"} a scene with more characters than anyone else outside the family, ${best===others ? 'all of them' : `${best} of ${others}`}.`",
    "say(`${list(lead.map(n=>pretty(n.id)))} ${lead.length>1?\"share\":\"shares\"} a scene with the most characters outside the family, ${best===others ? 'all of them' : `${best} of ${others}`}.`)")
sub("from ${d.circles.size} of the ${byGroup.size} circles", "from ${d.circles.size===byGroup.size ? 'every circle' : `${d.circles.size} of the ${byGroup.size} circles`}")

# the all-seasons tooltip leaves out the typical season's count
sub("over the ${SEASONS.length} seasons, and with about ${Math.round(d.typ)} in any one season.", "over the ${SEASONS.length} seasons.")

# a name that fits none of the four sides tries the four corners before it is left to the tooltip
sub("  if (d.x < CX) cands.unshift(cands.splice(1,1)[0]);\n",
    "  if (d.x < CX) cands.unshift(cands.splice(1,1)[0]);\n"
    "  const k = rr*0.75+3;\n"
    "  cands.push({x: k, y: -k, anchor:\"start\", box:{x0:d.x+k, x1:d.x+k+w, y0:d.y-k-h+3, y1:d.y-k+3}},\n"
    "    {x: k, y: k+h-3, anchor:\"start\", box:{x0:d.x+k, x1:d.x+k+w, y0:d.y+k, y1:d.y+k+h}},\n"
    "    {x: -k, y: -k, anchor:\"end\", box:{x0:d.x-k-w, x1:d.x-k, y0:d.y-k-h+3, y1:d.y-k+3}},\n"
    "    {x: -k, y: k+h-3, anchor:\"end\", box:{x0:d.x-k-w, x1:d.x-k, y0:d.y+k, y1:d.y+k+h}});\n")

# the big names choose their places first, so a big name is never forced over a small one placed before it
sub("for (const d of nodes.slice().sort((a,b)=>(b===STAR)-(a===STAR) || b.deg-a.deg)) {",
    "for (const d of nodes.slice().sort((a,b)=>(b===STAR)-(a===STAR) || MAJOR.has(b.id)-MAJOR.has(a.id) || b.deg-a.deg)) {")

# a play timer and the reveal's animation frame stop with the page
sub("finish();   // no opening animation here: the motion that matters is the seasons playing\n",
    'finish();   // no opening animation here: the motion that matters is the seasons playing\nsignal.addEventListener("abort", ()=>{ stop(); if (raf) cancelAnimationFrame(raf); });\n')

body = "\n".join(("  " + line if line else line) for line in src.rstrip("\n").split("\n"))
(OUT / "network.js").write_text(
    "// The Simpsons network chart, generated by scripts/sync-simpsons-chart.py from the charts project's chart.js.\n"
    "// signal aborts on page swap, so listeners on window and document do not outlive the article.\n"
    "// Unused code is the original's, kept so the copy stays a mechanical one.\n"
    "/* eslint-disable no-unused-vars, no-constant-condition */\n"
    "import * as d3 from 'd3'\n"
    "import 'd3-transition' // adds selection.transition and interrupt, which tree-shaking drops from the namespace import\n\n"
    "export function mountNetwork(DATA, signal) {\n" + body + "\n}\n",
    encoding="utf-8",
)

html = (RUN / "chart.html").read_text(encoding="utf-8")
start = html.index("const DATA = ") + len("const DATA = ")
data = json.loads(html[start:html.index(";\n", start)])
(OUT / "network-data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"network.js and network-data.json: {len(data['nodes'])} characters, {len(data['links'])} pairs, {len(data['episodes'])} episodes")
