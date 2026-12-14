% legacy_trf_prep.m
% An old-style analysis script of the kind many labs still run: no functions, no tests.
% Input:  eeg_segment.mat  (eeg [channels x samples] in microvolts, fs, audio [n x 1], fs_audio)
% Output: matlab_out.mat   (cross-correlation of the speech envelope with each channel)
% Runs in MATLAB with the Signal Processing Toolbox, or in GNU Octave with the signal package.

if exist('OCTAVE_VERSION', 'builtin'), pkg load signal; end
load('eeg_segment.mat');

% 1. re-reference to the average of all channels
eeg = eeg - repmat(mean(eeg, 1), size(eeg, 1), 1);

% 2. band-pass 1-8 Hz, Butterworth, zero phase (butter(2,...) for a band-pass gives order 4)
[b, a] = butter(2, [1 8] / (fs / 2));
eeg = filtfilt(b, a, eeg')';

% 3. downsample to 64 Hz
fs_new = 64;
eeg = resample(eeg', fs_new, fs)';

% 4. speech envelope: magnitude of the analytic signal, low-pass 8 Hz, then 64 Hz
env = abs(hilbert(audio));
[bl, al] = butter(4, 8 / (fs_audio / 2));
env = filtfilt(bl, al, env);
env = resample(env, fs_new, fs_audio);
n = min(length(env), size(eeg, 2));
env = env(1:n);
eeg = eeg(:, 1:n);

% 5. z-score
env = (env - mean(env)) / std(env);
eeg = (eeg - repmat(mean(eeg, 2), 1, n)) ./ repmat(std(eeg, 0, 2), 1, n);

% 6. cross-correlation at lags 0 to 400 ms (EEG lagging the envelope)
lags = 0:round(0.4 * fs_new);
xc = zeros(size(eeg, 1), length(lags));
for c = 1:size(eeg, 1)
    for k = 1:length(lags)
        L = lags(k);
        xc(c, k) = sum(env(1:end-L) .* eeg(c, 1+L:end)') / (n - L);
    end
end
[peak, ipk] = max(xc, [], 2);
peak_lat_ms = (ipk - 1) / fs_new * 1000;

save('-v7', 'matlab_out.mat', 'xc', 'peak', 'peak_lat_ms', 'lags');
fprintf('channels %d, samples at 64 Hz %d, best channel peak r = %.3f at %.0f ms\n', ...
        size(eeg, 1), n, max(peak), peak_lat_ms(find(peak == max(peak), 1)));
