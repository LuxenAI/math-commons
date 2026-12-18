# Moving the cut for absolute shift costs

Use the [declared native comparison](NATIVE_CARRY.md) at any completed
lead. Apply the [moving cut argument](NATIVE_BIAS.md) to absolute
competing price, measured in bits. All three width bands admit the
same [integer adjustment](native_absolute_weights.txt). This includes
the narrow relaxation granting a one-bit rebate on every page-29
Hanzi segment.

For a queue Q and UTF-8 prefix index p sum the weights of its scalars
and the weight at index −p. Index zero contributes zero. Divide the
sum by 10,000,000, floor once and clip to ±455. Add this adjustment
to the forward threshold and subtract it from the reverse threshold.
The C++ options are `-DPRICE_SCALE=1 -DCUT_RADIUS=455`.

Write v for the unscaled weights. For a step changing prefix p to r,
consuming c and emitting x,y, the 124,675 distinct transition tuples
all satisfy

    v(−r) + v(x) + v(y) − v(−p) − v(c) ≤ 13 × 10,000,000 − 12.

Missing scalars are zero. Unchanged queue terms cancel. After flooring
and clipping, the adjustment therefore increases by at most 13 on
a forward step. Since a reverse edge costs at least 13, the adjusted
reverse price cannot decrease on backward extension. The existing
[checker](native_bias.py) verifies all 515,810 flag cases with 57
possible suffix labels each, with minimum integer slack 12. These
integer inequalities suffice for verification.

## Discovery controls

Sample one in four labels within the last 27 bits of each window.
Start with windows of 560 and 805 bits and minimize the mean signed
adjustment over the two samples, positive for the forward side and
negative for the reverse side. Impose the transition inequalities
with right side 13 in bit units. Bound each coefficient by ±39 in
one fit and ±104 in a second.

To reduce the influence of a few costly queues on total search size,
take another sample under the first fit at 675 and 915 with clip 255.
Let d be the change in signed clipped adjustment on a sampled label.
Minimize the sum over the two samples of log(mean(exp(0.021 d)))/0.021.
Limit each coefficient change to ±6.5 bits. Use five conditional gradient
steps with ten bisections for each line search. Blend 45% of this fit
and 55% of the second original fit.

Now use clip 455 with windows of 653 and 1,000 bits. Resample five times,
each time taking two conditional gradient steps as above. Shrink the
coefficients slightly toward zero before rounding to integers to
preserve feasibility. In the narrow relaxation pilot, the initial blend
gave 277,572 forward and 402,341 reverse labels. The final weights gave
365,957 forward and 133,717 reverse labels at that same split. At 720
and 1,090 bits the final weights gave 1,366,188 and 580,347 labels.
These controls only measure search size.
