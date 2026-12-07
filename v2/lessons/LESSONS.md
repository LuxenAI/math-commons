# Lessons

Post-mortems of v2 runs, newest last. Each entry opens with a `<!-- lesson {...} -->` header
that `lib/lessons.mjs` parses. Only `- Lesson (role): ...` lines reach later packets, and
never the packets of the same problem or any packet whose problem a line names. Keep lesson
lines generic: no answers, no problem-specific constructions.

`mc lessons add ID --run RUN --worked "..." --failed "..." --lesson "attack: ..."` appends an
entry with the run's numbers filled in from its receipts; `mc lessons show ID --role attack`
prints what a role would see.
