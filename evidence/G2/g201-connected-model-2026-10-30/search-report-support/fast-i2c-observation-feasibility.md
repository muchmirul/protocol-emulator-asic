# Fast-I2C observation and scheduling feasibility — bounded analysis

Date: 2026-10-30. **Analysis only; no selected architecture or verified implementation.**

## Authority and conclusion

Read `AGENTS.md`, `docs/g1-approval.md`, `docs/workflow-separation.md`, `docs/workloads.md` §6 and `docs/reset-recovery.md`, together with the current theses and G2/task records in `notion-start.json` in this directory. This report adds no requirement, changes no numerical contract, reuses no archived implementation, and changes neither HDL nor Notion. Proposed additional bounds below are **capabilities to characterize**, not approved replacements for G1. No simulation, formal, synthesis, STA or electrical test was run.

- **Conflict:** a rising-edge-only 20 MHz scheduler cannot promise every no-stretch period in 2500..2631.579 ns when command-to-threshold delay independently varies over 0..100 ns on every edge. A maximum observation delay cannot fix this uncertainty.
- **Conflict under the stated independent-variation interpretation:** if the period endpoint is falling 0.3VDD or rising 0.7VDD, independent future output-start plus transition delays can span more than the entire 131.579 ns period band. Even a perfect timestamp and continuously adjustable issue time cannot predict that future delay.
- **Feasible under additional characterized bounds:** a concrete 52-tick period / 32-tick low-command split has room for conditioning, a validated source timestamp and finite control delivery. It needs narrow/correlated same-threshold output-delay variation, a qualified threshold interpretation, and a conditioning path with a proven minimum/maximum delay. A conditional example appears below.
- **Not established:** the complete existing electrical envelope, all spike phases including physical metastability, all waveform measurement endpoints, and a complete mapped candidate. This report does not prove G1 intrinsically inconsistent: its maxima do not require every implementation to exhibit independently varying worst-case delays. It does show that treating those maxima as an unconstrained adversarial delay model cannot support a universal pass.

## 1. Use explicit wire events, not an unspecified “edge”

Let `D_i` be a controller pull-low command, `U_i` its following release command, and:

```
F70_i = D_i + dF_i            falling 0.7VDD crossing
F30_i = F70_i + tf_i          falling 0.3VDD crossing
R30_i = U_i + dR_i            rising 0.3VDD crossing
R70_i = R30_i + tr_i          rising 0.7VDD crossing
LOW_i  = R30_i - F30_i
HIGH_i = F70_(i+1) - R70_i
```

This interprets G1's “output command-to-threshold-start” as the first threshold of the applicable 30–70% transition. Actual pads must justify this interpretation; delay to start moving from a rail is not the same endpoint. Assume `dF,dR∈[0,100] ns` only where no tighter capability has been qualified, `tf∈[15,150] ns`, `tr∈[20,200] ns`.

A period measured at falling 0.7VDD is:

`P_F70 = (D_(i+1)-D_i) + dF_(i+1)-dF_i`.

At falling 0.3VDD add `tf_(i+1)-tf_i`; at rising 0.7VDD the release-command interval has the differential of `dR+tr`. These are not interchangeable under independently varying edge shape. Likewise, `LOW+tr+HIGH+tf_i = P_F70`, whereas using the next fall gives `P_F30`. Do not quietly choose the easier reference or ignore between-cycle changes. The independent checker must document the period reference and retain the 0.3/0.7 endpoints for all pulse/setup/hold requirements.

Clock bounds:

- `Tmin = 49.995000500 ns`, `Tmax = 50.005000500 ns`.
- Minimum durations use Tmin; maximum delays use Tmax.
- `5*Tmax = 250.025002501 ns`: five cycles are **not** within 250 ns.

For N command ticks and complete same-threshold command delay `x_i`, the sufficient fixed-schedule period inequalities are:

```
N*Tmin + min(x_(i+1)-x_i) >= 2500 ns
N*Tmax + max(x_(i+1)-x_i) <= 2631.578947 ns
```

For symmetric differential bound `|Δx|≤J`, N=51 permits `J≤49.745025 ns`; N=52 permits `J≤31.318921 ns`. These are **consecutive-edge** bounds, not absolute maximum delays. A fixed 100 ns delay can cancel in a period; independently varying 0..100 ns cannot.

### A concrete failure, without appealing to an inefficient program

At nominal 50 ns ticks, suppose the previous falling-start delay is known perfectly to be 10 ns. To cover next delay `dF∈[0,100]`, the next integer command separation `k*T` must lie in `[2510,2541.578947] ns`. No clock edge lies there: 50 ticks can produce 2490 ns; 51 ticks can produce 2640 ns. Choosing the next command adaptively cannot remove the unknown *future* delay. This counterexample is already inside the allowed clock envelope and proves the rising-edge-only universal schedule claim false.

For `F30`, future `dF+tf∈[15,250]` spans 235 ns. For `R70`, `dR+tr∈[20,300]` spans 280 ns. Each exceeds the 131.579 ns period band before command quantization. If those future contributions are genuinely independent and unknown, no causal issue-time choice can cover all of them. Extra phases/faster actuation can address the 50 ns lattice problem, but not this wider unpredictable future delay. A correlation, a narrower qualified bound, or a different owner-reviewed requirement is necessary; none is silently assumed here.

## 2. Conditioning: phase arithmetic is not a pad/synchronizer proof

At fmax a 50 ns pulse can cover **two** adjacent samples because Tmin is slightly below 50 ns. Thus two equal samples, or a two-flop synchronizer alone, cannot prove rejection. For an ideal Boolean input sampled without aperture/metastability ambiguity, **three consecutive equal samples** reject every ≤50 ns opposite-state pulse: first-to-third spacing is `2*Tmin = 99.990001 ns > 50 ns`. The stable output changes only after three samples of the new level; it otherwise holds. The same rule must apply to high and low spikes on both SCL and SDA.

This elementary phase result assumes:

1. Physical ≤50 ns spikes map to a bounded Boolean pulse width at the sampler. Threshold placement, hysteresis and rise/fall propagation asymmetry must not stretch the relevant pulse to three sample instants. More generally its width plus the qualified aperture/ambiguity allowance must be strictly below `2*Tmin`.
2. The accepted sample sequence does not acquire additional asserted samples from unresolved metastability or reconvergence. A first-stage sample is not a legal program observation.
3. High and low qualification is related to the required 0.7VDD/0.3VDD crossings. A Schmitt input switching high below 0.7VDD cannot directly timestamp guaranteed wire-high; a bounded threshold correction must be added.

A real synchronizer has a probabilistic metastability-resolution tail, not a mathematical finite worst-case guarantee. Library/device parameters, resolution time, CDC topology, input slew and the required reliability criterion remain qualification obligations. A digital phase sweep is not proof of “every physical spike” immunity. Schmitt hysteresis ≥0.05VDD, compatible input thresholds, loading/unpowered behavior and a qualified analog front end remain necessary even with digital filtering.

### Explicit alternatives and their costs

**A. Conventional same-edge chain — conflict if budgeted as five cycles.** Two rising-edge synchronization stages, followed by registered three-sample qualification (consuming old synchronized samples), can take almost five periods from an arbitrary input transition to qualified state. Adding pad/logic makes its strict ≤250 ns claim worse. A pure combinational consensus can be visible earlier, but a registered consumer on the next rising edge still costs that edge; it must not read newly updated registers as old state. Hazard freedom also needs justification.

**B. Qualified half-cycle acceptance — conditionally within 250 ns.** Consider rising-edge registers `s1←pin`, `s2←old(s1)`, `h1←old(s2)`, `h2←old(h1)`. A falling-edge register changes the accepted level only if the current `s2,h1,h2` all agree. If the first new sample enters s1 at edge e1, agreement is available after e4 and is accepted at e4+half-cycle. The accepted-state latency is at most `4.5*Tmax + pad/logic = 225.022503 ns + pad/logic` for a qualified 50% phase relation. A **proposed** combined non-cycle allowance of 20 ns gives 245.022503 ns, leaving 4.977497 ns against the unchanged 250 ns budget.

This is an added clock-phase/resource proposal, not a free scheduler: both-phase cells/clock distribution, bounded duty cycle/jitter, half-cycle setup/hold and path delay require implementation evidence. Without a duty guarantee replace half-T by its qualified maximum. The following rising-edge consumer adds up to half a cycle; it belongs in the separately charged control path. No metastability extra-cycle allowance fits automatically. A more conservative registered filter, independently clocked faster sampler, or qualified analog spike filter are alternatives, but each needs its own fixed clock/connectivity/cost and end-to-end analysis. They are not selected hardware or permission to change 20 MHz.

## 3. A concrete conditional timestamp/control connection

The following is a **feasible-under-X timing construction**, not a model or complete protocol mapping. Its new numbers are example capability assumptions, not changed G1 constants:

- `dF,dR∈[20,30] ns` at the threshold-start endpoints above.
- Sampling Boolean high cannot precede R70; threshold-to-sampler propagation ≤15 ns. The conditioning path has the ≤20 ns combined non-cycle allowance in alternative B and no additional sample-latency ambiguity in its declared digital abstraction.
- The controller has actual fixed paths for a free-running counter → sample-source tag → candidate tag → qualified tag → deadline/age compare → prearmed low/release action → safety-masked OE. Source tags may be inferred from a proved fixed pipeline offset; they are not timestamps invented after a branch.
- Loaded actions and outgoing SDA data are already delivered to finite holding state before their deadlines. No same-edge new-state bypass or free memory/branch is assumed.

Choose `D_(i+1)-D_i=52 ticks`, `U_i-D_i=32 ticks`, so release-to-next-low command is 20 ticks. Straight interval arithmetic gives:

| Quantity | Guaranteed conditional bound |
|---|---:|
| LOW | `32*Tmin -10 -150 = 1439.840016 ns` ≥1400 |
| HIGH | `20*Tmin -10 -200 = 789.900010 ns` ≥750 |
| P_F70 | `52*Tmin-10 .. 52*Tmax+10 = 2589.740026..2610.260026 ns` |

The parent's separate 64-vertex arithmetic record, `fast-i2c-conditional-interval-arithmetic.json`, checks these expressions only. It does not validate the circuit or another period endpoint.

**Critical qualification:** this period result permits arbitrary listed transition durations only for the explicitly stated F70 reference. To claim the same period band at F30 or R70 requires the full `dF+tf` or `dR+tr` consecutive-edge difference to fit the applicable 31.318921 ns bound. One conservative sufficient example is `|ΔdF|,|ΔdR|≤10 ns` and `|Δtf|,|Δtr|≤20 ns`, making each complete differential ≤30 ns; then the period lies in `2569.740026..2630.260026 ns`. Fall/rise absolute values may still occupy their full G1 ranges across fixtures/corners, but are **not independently allowed to jump between extremes every cycle** in this conditional claim. Such edge-to-edge correlation is presently unmeasured. Do not label the full unconstrained G1 envelope passed.

### Protect actual high time using a valid source tag

Retain the timestamp `S` of the first sample in the eventual three-sample accepted run, not the time when late accepted state is consumed. A candidate tag from a rejected pulse is invalidated; it cannot authorize an output. Under the specified threshold premise, actual `R70≤S`, so waiting from S is conservative. In contrast, `observed−250 ns` is not a conservative latest-high estimate.

For no stretch, R70 reaches the sampler within `30+200+15=245 ns` after release. Therefore the first high source sample is no later than the fifth rising edge after release (edge37 for release32). Alternative B accepts it by edge40.5; rising-edge control can use it at edge41, leaving eleven full ticks before the planned edge52 command.

Require the old, qualified tag to be valid, the accepted SCL level to be high, and `command_time−S≥15 ticks`. With the **characterized minimum** dF=20 ns, actual high is at least `15*Tmin+20=769.925007 ns`. The planned edge52 meets this guard even at the latest no-stretch source sample37. Thus high-time protection is tied to a qualified actual-line observation, not simply the release command; its control delivery has finite slack. Without a positive output-delay minimum, 15 ticks alone fail 750 ns and require a different guard/schedule.

If the guard is not ready because of target stretching, hold release and explicitly rebase the following action from the validated source tag. The no-stretch rate claim does not apply to added stretching. The 22,000-tick wait continues independently and expires with priority over coincident recognized high. No pending deadline may drive after STOP/fault/reset.

For SDA response, account separately for accepted input, next-edge control, branch/data access and output: e.g. `250 + 4.5*Tmax +100+200 = 775.022503 ns <800 ns`. This is only a finite path allocation; a mapping must demonstrate that its half-cycle acceptance-to-consume plus all remaining control/memory takes at most 4.5 ticks. Five full ticks at a full 250 ns observation allocation yield 800.025003 ns and fail. SDA may change only after confirmed SCL-low, and its 200 ns setup plus every START/repeated-START/STOP guard remain separate checks.

## 4. Minimum information and safety paths the model must expose

Minimum *roles*, not a selected cell/register count or ISA:

- Per observed line: qualified threshold source, synchronizer state, sample history/stability count, accepted level and validity. Timestamped design additionally retains candidate/source epoch and accepted epoch with explicit validity and pulse-rejection rules. A fixed delay offset may replace tag transport only if it is proved for all allowed sample cases.
- Time/control: finite edge counter, release/deadline/source-age comparison, qualified-high wait state, finite pending action and its valid bit, fetched control/data holding state, and explicit cancel/rebase semantics. At least G1's 16-bit short-interval capability; wrap-safe comparisons and the separate 21-bit RUN watchdog. No unbounded timestamp arithmetic or unlimited command queue.
- Data: TX byte/bit source to SDA low/release selection, qualified SDA to RX/ACK capture, finite byte/bit/phase and initialized-count state. Prefetch/port arbitration and allowed simultaneous capture/advance/OE effects must be specified. An operations list without these connections cannot establish the timing.
- Safety: asynchronous reset/selection mask; physical STOP and independent watchdog preempt all pending effects; timeout wins same-edge completion; output policy never permits drive-high. Fault invalidates image/arm, freezes only complete RX prefix and requires recovery/reload. Filters/timestamps/pending actions must have defined reset validity and cannot revive an aborted run. Clock loss still requires the G1 asynchronous reset/selection-isolation path.

## Handoff

Review a chosen conditioning/timestamp path and its old-state update table first. Then model the finite control delivery and independent threshold waveform checker, retaining the conflicts above as negative cases. Characterize threshold interpretation, pulse distortion, metastability reliability, clock duty/jitter, pad min/max/differential delays and edge-to-edge correlation before expanding the conditional claim. Complete all W/R/combined/special-phase/data/setup/fault traces before candidate acceptance. No owner-reviewed requirement change is proposed or presumed by this report.
