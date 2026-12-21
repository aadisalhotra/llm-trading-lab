# H-RES-130 — The Pre-Tick OSF Update, the Dashboard's Fee Basis, and the August Audit Halt

- **Status:** Research's ruling of 2026-12-20 on H-RES-130. Zero markers.

## 1. The OSF update: confirmed, with its contents split in two

A single update after the Go/No-Go and before the first tick of 2027-01-04 is the right instrument. Files cannot be added after submission, so the update carries text and hashes. It has two parts, because they are different kinds of thing.

**Part A: amendments.** Changes to registered text, each a dated row in PRE §5. Today there is one, the return basis of 2026-12-20. The update gives:
- each row verbatim;
- the commit on main where it landed;
- PRE's sha256 at that commit;
- `v1.json`'s sha256 at that commit, since its `amendments` mirrors §5.

**Part B: outcomes the registration said would be recorded before the first tick.** These are branches the deposited rules provide for, not changes to them:
- **The Google arm's gate outcome and the final cohort,** which PRE's 2026-12-17 row says are "recorded before the first confirmatory tick".
- **(V)'s state at go-live.** If it stays in shadow, that is the branch `tick_admission_guards_ruling.md` §3 item 3 provides: go-live on the fail-stop. That registration is incorporated by §3.11. The deposited prose names no enforcement state, so this is a disclosure, not an amendment.

Each outcome names the ledger entry that records it. Calling either one an amendment would overstate what changed.

**The justification text** says that every item was settled before any Phase B data existed. It names the date and time of the first tick for comparison.

**Conditions:**
1. **Timing.** The Go/No-Go falls on 2026-12-31 or 2027-01-02, and 2027-01-02 and 01-03 are a weekend. The update is submitted and approved, by the PI's father as admin, before 09:00 ET on Monday 2027-01-04. The approved update's timestamp is recorded in the ledger. An update approved after the first tick is still filed, but its justification then says so.
2. **Completeness.** Part A lists every §5 row dated after the deposit and before the first tick, and nothing else. If an amendment arises after the update and before the first tick, it gets its own update before that tick. From the first tick on, any amendment says it was made after Phase B data existed.
3. **The draft.** Research drafts the update text by 2026-12-30. Part B is written in both branches, (V) enforcing and (V) in shadow, and with both Google outcomes, so the hub picks the branch that applies at the Go/No-Go and adds nothing new.

## 2. The dashboard's fee basis: no objection

Net with gross alongside from when the fee model lands, and "before venue fees" until then, matches §5 of `h_res_126_go_live_rulings_2026-12-20.md`. Two points for the build:

- **When the model lands, January's figures change.** They are restated to net by the replay from 2027-01-04. The dashboard shows that switch with a dated note, so that a figure a reader saw in January and a different one in February are both explained.
- **Labels for the other figures.** SPY is labelled as total return with no fees. Paper books (DeepSeek, and any fallback on paper) are labelled "paper: no venue fees" wherever they appear beside venue books.

## 3. The August conservation-audit halt: one check before diagnosis

Classification waits for Operations' diagnosis. One cause should be ruled out first, because it would make the 54 violations an artifact of the audit rather than a fact of the books.

`h_res_62_conservation_audit_rulings_2026-12-12.md` rules that the audit replays each fill under the rule in force at that fill. The 12-17 build sweep (A13) found the builder still replays under today's rule. In August the v3 regime allowed shorting, from 2026-07-01 to the v4 boundary. Under today's long-only rule, replaying v3 `SHORT` and `COVER` fills would itself produce violations.

**The first check:** does the halt reproduce when 7 to 10 August are replayed under v3's rules?

- **If it does not,** the halt is A13's defect showing up. The fix is A13's build, and the pilot record is untouched.
- **If it does,** the violations are in the pilot book. Research then classifies them from the diagnosis. That covers whether `SHORT` against a long holding was emitted by the model, mapped by the executor, or booked by the ledger. It also covers how pilot-window figures that include those days are annotated.

Either way it is pilot data and touches no confirmatory estimand.

## 4. The generator

Noted: the rulings check is limited to the folder as at C, and deposited rulings are checked byte-identical. That keeps the generator a record of the deposit while new rulings land.
