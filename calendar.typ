#set page(paper: "a4", flipped: true, margin: 11pt, columns: 3)

#show table.cell.where(y: 0): strong

#set table(
  columns: (auto, 1fr, auto),
  align: (right, left, right),
  stroke: (x: none, y: 0.5pt + gray),
)

#let day(dayOfMonth, dayOfWeek, label, background) = (
  table.cell([#dayOfMonth], fill: background),
  table.cell([#dayOfWeek], fill: background),
  table.cell(text([#label], style: "italic", size: 9pt), fill: background),
)
#let endOfWeek = table.hline(stroke: 3pt + red)

