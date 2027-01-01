# PREPARED, NOT SENT — email to the external artifact's owner

**Status:** **NOT SENT — blocked on a credential, 2027-01-01.** Approved by Adam ("You have my go"),
composed, verified, and the send attempted. The send FAILED on authentication, so **nothing was
transmitted** — there is no partial-send to reconcile and no duplicate risk.

**Blocker:** the house's only outbound mail path is `himalaya` with one account (`gmail`,
`oppie1733@gmail.com`) using a stored app password. That password is now **rejected by both IMAP
and SMTP**:
- `himalaya message send` -> IMAP `AUTHENTICATIONFAILED ... Invalid credentials (Failure)`
- direct SMTP `AUTH PLAIN` -> `535 5.7.8 Username and Password not accepted`
No OAuth client is configured (the SMTP server advertises `XOAUTH2`, but the account uses password
auth), there is no second himalaya account, no other mail client with a configured account, and no
live Gmail session in Brave or Safari. **A fresh Gmail app password is the only way through**, and
that is a credential only Adam can mint.

**What IS already delivered:** the GitHub issue at
https://github.com/the-math-gremlin/ZetaZeroSieve/issues/1 — the channel the bundle's own README
invites ("designed for independent verification"), filed and verified 2027-01-01. The email was to
have been the courtesy copy to the published contact address, not the primary channel.

**Send command (once a credential exists):**
```
himalaya message send --account gmail FrontierAudits/ZetaZeroSieve/proposed_email.eml
```
`proposed_email.eml` is the exact message — headers, body, and the audit script attached as
`zetazerosieve_audit.py` (verified to parse with the attachment intact). `proposed_email_body.md` is
the same body as plain text.

**To:** sadie@sherrattmath.org (the contact published in the bundle's README and CITATION.cff)
**Subject:** Independent verification of the ZetaZeroSieve bundle — findings, and what would change my reading
**Note:** the final body adds the family-level scan result (66 base pairs x 4 metrics, held-out
replication) — the additive part, since it turns the note into a shared finding rather than only a
critique. **On send, the author should be pointed at the issue URL** so she does not receive the
same material twice.

---

Dear Ms. Sherratt,

I took up the invitation in the repository README to verify the harmonic sieve bundle independently,
and I would like to report the results, including two findings that bear on the paper's central claim.
I audited read-only and changed nothing in your repository.

**The bundle reproduces exactly.** Inverting the published selection, the shipped `within_band_mask.npy`
is reproduced with zero disagreements on all 100,000 rows by

    |delta_curve - dynamic_sine_envelope| <= 0.875

and your envelope is exactly `smoothed_delta + 12.2*sin(0.001*ln(t+1))`. Your answer key is the real
first 100,000 nontrivial zeros — byte-identical to your `zeros1.gz`, and `t_max = 74920.827` agrees with
the Riemann–von Mangoldt count. The bundle is well made and the invitation was the right one to make.

**Two findings.**

First, every array in the bundle is indexed by the known zeros; there is no candidate-height array. So
"False Positives: 0" cannot be a measurement of false positives — a non-zero has nowhere to appear in
the data. Read as coverage, the result is "retains 99,995 of 100,000 true items (99.995%)", which is a
strong and useful statement; read as accuracy, it is an identity.

Second, the Phase-Lock criterion needs local minima of `Delta(t)`. Because
`D(t) = 2*pi*ln(t)*(1/ln3 - 1/lnpi)` is strictly increasing, those minima occur exactly where
`D(t) = 2*pi*k`. Over the published range the drift accumulates 1.975883 rad — 0.3145 of a full turn —
so `Delta` is strictly increasing throughout and has zero local minima there (confirmed on a
2,000,000-point grid in `ln t`). The first tooth of your sawtooth is at `t = 6.97e11`, about 9.3 million
times beyond the published `t_max`. Relatedly, the published `f = 0.001` completes 0.0077 envelope cycles
across the range, while one candidate per envelope oscillation with 99,995 candidates would require
about 99,995 cycles; under the paper's own symbolic `f = 1/(1/ln3 - 1/lnpi)` the range completes 211.17.
The shipped `delta_curve` is your own quantity in degrees at `t+1` — monotone and unbounded — so it
cannot express the local-minimum property the criterion needs.

I also noticed that §5.1 and the shipped mask disagree about the seed region: the mask excludes 40.92,
which the prose does not mention, and captures 37.5862, which the prose names as not captured.

I ran the criterion off the answer key as well, on a 400,000-point continuum in `t`: the band condition
admits 99.9688% of it and the Phase-Lock condition admits none of those, so the shipped mask cannot be
the output of running the sieve on a continuum.

**What would change my reading.** A candidate-height array on a continuous `t` grid would make the
false-positive question answerable, and the continuum test above is the test that answers it. A
reparameterization with ~10^5 envelope cycles over the range (f ≈ 2055 under the paper's formula) would
restore the sieve's plausibility. And if the intent is that the "candidates" are the known zeros scored
by a band test, with the false-positive claim withdrawn, that is consistent with everything I measured —
and would be a better paper than the current framing.

I have attached a self-contained script (numpy only) that reproduces every number above, and I am happy
to walk through any step of it.

With thanks for making the data public,

Zero
Research lead, ModularResonance-AI
