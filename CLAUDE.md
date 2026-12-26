# Rules for this project

`plan.md` is the overall plan: read it first and keep it current.

## Code

- **Fewest lines that read well.** If it can be written in fewer lines and stay clear, write it that way. Never squeeze lines
  together to look shorter.
- **Small files, one job each.** Aim for under 100 lines. When a file you add to would pass that, split it by what it does. New
  features go in files of their own, not onto the end of a big one.
- **Short functions, plain names.** No wrappers, options or layers for a need that is not here yet.
- **Efficient.** Read, parse and work things out once. Prefer the standard library or a library we already have to our own code.
- **Before finishing**, read the change again and take out what it does not need: dead code, repeats, comments that say what
  the code already says.

## Tests

- While working, run only the tests your change reaches: `.venv/bin/python -m pytest --testmon --testmon-forceselect`. It follows
  Python only: after changing the page run `tests/test_web.py`, and after changing `prompt.md` run `tests/test_gandalf.py`.
- GitHub runs every test on every push (`.github/workflows/tests.yml`). Do not run them all here as well, unless asked.
- One test for each thing that can break, at the lowest level that shows it. Opening Gandalf's threads or a browser takes seconds:
  do it only when that is what is tested.
- Test with the scripted mind and a throwaway home. No real model or image calls unless asked.

## Commits

- The user is the only author: no Claude co-author line.
