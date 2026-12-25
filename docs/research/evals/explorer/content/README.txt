One post per block. The build ignores this file.
# id | topic        topic is only needed for papers
h  cover headline       n  big number | its label
a  what it is about     d  what they did
f  a finding (repeat)   c  chart title | unit | label=value; ~label=value   (~ draws the bar grey)
g  figure number | caption in our words   (g! places it before the findings)
w  what it means for Gandalf              s  only a summary or snippet was read
v  the slides use figures from the full paper that differ from its abstract
Captions: papers show the abstract from papers.json; every other post has a paragraph in ../captions/, one block per id.
Dates: papers.json for arXiv papers, ../dates.json for the rest. ~ marks a last update, @ the year a case library files it under.
Venues: ../venues.json, from the conferences' own lists, the papers' first pages, arXiv notes and Semantic Scholar. No entry means none was found.
