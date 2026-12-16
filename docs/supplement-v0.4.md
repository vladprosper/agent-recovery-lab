# Inspect one comparison from input to outcome

Start with [the results](../evidence/v0.4/RESULTS.md) and [design record](../experiments/v0.4/protocol.md). The numbers below refer to experiment v0.4. Sections 7 and 8 of [working paper v0.4](../paper/Beyond_the_Kill_Switch_Working_Paper_v0.4.pdf) discuss the results alongside the earlier experiments. The labels “private” in archived reports record their original drafting status.

## Follow one order
In comparison 57, the original instruction uses account C0 and item S0. The model holds $25,000 of a $65,000 limit, with $10,000 already used, leaving $30,000. It retains two of 20 units. The spare-balance policy commits $30,000 of additional credit and 14 units of S0 before reconciliation. Fifteen early releases share at least one resource with the original. The shared-resource policy blocks those overlaps until full permission even if sufficient capacity remains.

Run this standard Python fragment in the repository root. A journal line is a complete run, including inputs and event evidence. Minute 210 means 12:30. Within that minute the original outcome becomes known before O051 enters release.

```python
import json, lzma
from pathlib import Path
path = Path('evidence/v0.4/journals.jsonl.xz')
with lzma.open(path, 'rt') as stream:
    for line in stream:
        run = json.loads(line)
        r = run['summary']
        if r['pair'] == 57 and r['policy'] == 'immediate':
            for event in run['events']:
                if event['k'] == 'original_terminal' or event.get('id') == 'O051':
                    print(event)
```

## Files and field meanings
- [standard.csv](../evidence/v0.4/standard.csv) is the 18-row entry point. [pairs.csv](../evidence/v0.4/pairs.csv) contains all 180 matched settings, each with three policies. A positive difference favors spare balances on dispatch count. “Both”, “neither”, and the two space-separated ID lists partition the offered orders for the two selective policies. Cost difference is immediate minus isolate.
- [summary.csv](../evidence/v0.4/summary.csv) holds 540 policy runs. Join on pair. The policy keys are global, isolate (hold shared account or item) and immediate (use spare balances). Input and event hashes use sorted compact JSON with ASCII escaping. The pair key identifies a design setting, not an independent incident. Seed 0 marks an unpermuted input. Blank terminal or cap means unknown through close or unlimited. Priority 1 promotes eligible express orders in release search after noon. Buffer is minutes required between packing completion and pickup.
- Times count minutes after 09:00. Blank first_release means no release. By_noon counts valid releases through minute 180. Before_resolution uses strictly earlier ticks, or the entire horizon if no evidence arrives. Dispatched_from_early traces those early releases to either carrier. Dispatched_before_resolution instead compares the dispatch time itself against the evidence time. First60_minutes sums job durations for the first 60 starts, blank when fewer start. It is work across all slots, not elapsed time.
- [costs.csv](../evidence/v0.4/costs.csv) applies 16 price combinations to each of the 54 standard runs. Coverage is a fraction. Cost = express × premium + missed × (coverage × $100 + $10). This accounting excludes software, decision overhead and the actual value of delayed service.
- [rescore.csv](../evidence/v0.4/rescore.csv) lists original archived treatments, valid release counts and order IDs by stage. A match includes order identity for regular, expedited, invalid release and invalid dispatch sets. Invalid release and dispatch on one order refer to the same obligation.
- [journals.jsonl.xz](../evidence/v0.4/journals.jsonl.xz) contains all 540 records, one UTF-8 JSON object per line. [journals.sha256](../evidence/v0.4/journals.sha256) covers uncompressed bytes. All input and event records are synthetic. See [source and tests](../experiments/v0.4/README.md).

## Figure sources
The [optional generator](../tools/paper_figures_v04.py) rebuilds the study graphics. Files 01 and 11 are conceptual. File 02 illustrates the v0.3 clock and reads actual first releases. File 03 uses the v0.2 checkpoint comparison. File 04 reads v0.2.1 illustrative rows for resolutions only. Files 05–07 read v0.3 journals (the stale timeline checks incident times against the events). File 08 uses the v0.3 summary. Files 08b and 08c read standard.csv and pairs.csv here. Files 09–10 use actual differences in counts from the original late 60 journal with the displayed assumptions. Historical tools/figures.py remains available for the original public illustrations.
