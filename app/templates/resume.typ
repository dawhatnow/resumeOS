// One-page, single-column resume. All content arrives as JSON in
// sys.inputs.data (see app/render.py); strings are inserted as plain text,
// so nothing in the warehouse is ever parsed as Typst markup.
//
// Every vertical gap is a multiple of `u`, which the fit loop stretches or
// squeezes so the page looks full without changing the proportions.

#let data = json(bytes(sys.inputs.data))
#let st = data.style
#let accent = rgb(st.accent)
#let ink = rgb("#1a1a1a")
#let muted = rgb("#555555")
#let u = st.at("space", default: 1.0)
#let lead = calc.min(0.42 + 0.18 * u, 0.66) * 1em
// Headings always stand clear of the text above, however tight the page.
#let gap(ideal, extra) = calc.max(ideal * u, lead.em + extra) * 1em
// A very full page also gets slightly narrower margins.
#let trim = (1 - calc.min(u, 1.0)) * 0.16in

#set document(title: data.name + " — Resume", author: data.name)
#set page(paper: data.at("paper", default: "us-letter"), margin: (x: st.margin_x * 1in - trim, y: st.margin_y * 1in - trim))
// No ligatures: some resume scanners misread "fi" and "tt" glyphs.
#set text(font: st.font, size: data.font_size * 1pt, fill: ink, hyphenate: false, ligatures: false, number-width: "proportional")
// Optimized breaks avoid leaving one word alone on a bullet's last line.
#set par(justify: false, leading: lead, spacing: lead, linebreaks: "optimized")
#set text(costs: (runt: 400%))
#set list(indent: 0.35em, body-indent: 0.55em, spacing: lead + 0.12em * u, marker: text(fill: accent)[•])
#show link: set text(fill: accent)

#let maybe(value) = if value == none { "" } else { value }

#let section(title) = block(
  width: 100%, above: gap(1.15, 0.3), below: gap(0.65, 0.0), sticky: true,
  inset: (bottom: 0.36em), stroke: (bottom: 0.6pt + accent),
  if st.heading == "caps" {
    text(size: 0.95em, weight: "bold", fill: accent, tracking: 0.1em, upper(title))
  } else if st.heading == "bold" {
    text(size: 1.08em, weight: "bold", fill: accent, title)
  } else {
    text(size: 1.18em, weight: "bold", fill: accent, tracking: 0.03em, smallcaps(title))
  },
)

// Left text wraps; the right column (dates) stays on one line, flush right.
#let row(start, end) = grid(
  columns: (1fr, auto), column-gutter: 1.5em,
  start, align(right, text(fill: muted, end)),
)

#let entry(first, rows, body) = block(width: 100%, above: if first { 0pt } else { gap(0.9, 0.17) }, below: 0pt, {
  stack(spacing: lead, ..rows)
  if body != none { block(above: lead + 0.14em * u, below: 0pt, body) }
})

// Header
#align(center, {
  block(below: 0.85em, text(
    size: 2.2em, weight: "bold", tracking: 0.01em,
    fill: if st.theme == "modern" { accent } else { ink }, data.name,
  ))
  block(above: 0pt, below: 0pt, text(size: 0.96em, data.contact.map(c =>
    if c.url == none { c.text } else { link(c.url, c.text) }
  ).join(h(0.55em) + text(fill: muted)[|] + h(0.55em))))
})

#for sec in data.sections {
  if sec.kind == "education" and sec.entries.len() > 0 {
    section("Education")
    for (i, e) in sec.entries.enumerate() {
      let rows = (row(strong(e.school), maybe(e.dates)),)
      if e.degree != none { rows.push(emph(e.degree)) }
      for d in e.details { rows.push(d) }
      entry(i == 0, rows, none)
    }
  } else if sec.kind == "items" and sec.entries.len() > 0 {
    section(sec.title)
    for (i, e) in sec.entries.enumerate() {
      let head = strong(e.title)
      if e.tech.len() > 0 {
        head += text(fill: muted)[#h(0.4em)|#h(0.4em)] + emph(e.tech.join(", "))
      }
      let rows = (row(head, maybe(e.dates)),)
      if e.org != none or e.location != none {
        rows.push(row(emph(maybe(e.org)), emph(maybe(e.location))))
      }
      entry(i == 0, rows, if e.bullets.len() > 0 { list(..e.bullets.map(b => [#b])) })
    }
  } else if sec.kind == "awards" and sec.entries.len() > 0 {
    section(sec.title)
    list(..sec.entries.map(a => [#a]))
  } else if sec.kind == "skills" and sec.entries.len() > 0 {
    section("Skills")
    let groups = sec.at("groups", default: ((name: "Technical", skills: sec.entries),))
    stack(spacing: lead + 0.12em * u, ..groups.map(g => par[#strong[#g.name:] #g.skills.join(", ")]))
  }
}
