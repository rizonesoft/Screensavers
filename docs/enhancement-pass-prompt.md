# Prompt of an enhancement pass

`python3 scripts/enhancement-pass.py` fills this and gives it to the pinned reviewer with the pictures. The rule is `design/SPEC.md` "Enhancement passes". Everything above the line is for the people and agents who change this file; the reviewer gets what is below it.

The script reads the reply, so a change of the format here is a change of `read_reply` there. The reviewer is never told which picture is newer, and gives no verdict on the pass. A further question (`--ask`) is asked in a second run, once the verdict stands, about the pictures after the change alone.

---

You are a careful art director. You are shown pairs of pictures of a screensaver. The two pictures of a pair show the same place at the same moment, drawn in two ways, called a and b. Which way is a changes from pair to pair. Judge the pictures alone: this folder holds nothing else, and you need no file, no tool and no command.

Look at every picture at its full size. A pair of strips has 8 frames for each side, one after the other in time: judge how things move from frame to frame.

The pictures are attached in this order:

{pictures}

For each pair, say which one looks better to somebody who watches it: truer to nature, richer in detail, more pleasing in light and movement, freer of faults. A difference you can measure but not see is no difference: that pair is equal.

{gaps}

Then name the clear gaps you see yourself: what still keeps a picture from looking as good as the best film or photograph of such a place would. Only clear ones, one a line, each with the pair, the side where it is seen and what it is in a few words. Do not repeat a gap you were asked about above.

Answer in exactly this form and write nothing else:

{form}
