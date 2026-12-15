# R analysis

Run from the repository root with base R.

    Rscript analysis/fusion.R
    Rscript analysis/monitor.R analysis/example.txt

The first command simulates eight seconds of noisy motion at 200 Hz with gyro bias and a vertical acceleration burst. It checks the filter against ground truth and saves results/fusion.csv and results/fusion.pdf. Gyro columns are body rates after firmware sign conversion. This is synthetic data.

For real data, copy plain 115200 baud MODE 0 output without timestamps to a text file. Replace analysis/example.txt with its path. The second command writes results/monitor.csv and results/monitor.pdf. Missing radio values become NA. The monitor streams estimated angles at about 6.7 Hz and cannot reconstruct the full-rate raw IMU samples.
