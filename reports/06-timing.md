# 06 / Recording timing

Run `python -m lab.timing --demo` to reproduce the synthetic baseline. The generator produces 1,500 samples with 1,499 intervals of 20 ms. This checks the analysis code only. The physical sensor gate remains open.

Run `python -m lab.timing --csv capture.csv` on a [dashboard recording](../lab/BENCH.md). Save the JSON alongside the original file and the [run details](05-validation.md). The histogram maps interval lengths in milliseconds to counts. Sample numbers start at one.

The tool flags intervals longer than 30 ms for review, using 1.5 times the nominal 20 ms period as a screening threshold. A gap alone cannot establish its cause. Duplicate or decreasing times stop analysis so resets cannot silently distort the histogram. The timestamps describe recorded samples only and cannot establish controller loop timing.
