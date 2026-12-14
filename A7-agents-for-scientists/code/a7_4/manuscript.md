# Cortical tracking of speech in noise depends on listening effort

*A made-up manuscript excerpt for Course A7.4. The study does not exist. Six errors of
different kinds were planted in it on purpose, and one result that looks wrong but is not;
the lesson lists them.*

## Abstract

Twenty-four adults listened to an audiobook in quiet and in two levels of babble noise while
128-channel EEG was recorded. Envelope reconstruction accuracy decreased with noise, and the
decrease predicted self-reported listening effort.

## Methods

Twenty-six participants were recorded. Two were excluded because of excessive artefacts,
leaving 24 for analysis (14 women, 10 men; age 19 to 34). EEG was band-pass filtered between
1 and 8 Hz and re-referenced to the average of all channels. A backward model (decoder) was
trained with leave-one-trial-out cross-validation (Crosse et al., 2016), following the
approach of earlier work on natural speech (Di Liberto et al., 2015; Broderick et al., 2019).

## Results

Reconstruction accuracy was higher in quiet than in the low-noise condition, t(23) = 2.31,
p = .030, and the difference between the low- and high-noise conditions was also significant,
t(23) = 1.48, p = .015. A repeated-measures ANOVA showed a main effect of condition,
F(2, 46) = 4.12, p = .023. Peak latency of the decoder weights also varied with condition,
F(2, 44) = 3.05, p < .05. Across all 25 participants, the drop in accuracy from quiet to
high noise correlated with listening effort, r(22) = .41, p = .047. Women and men did not
differ in how often they reported losing the thread of the story, χ2(1) = 3.20, p = .07.
The quiet-condition accuracy was above the chance level estimated with circularly shifted
envelopes, t(23) = 2.07, p = .049.

These results agree with reports that attention shapes envelope tracking in multi-talker
scenes (O'Sullivan et al., 2015; Ding & Simon, 2012) and that tracking in noise predicts
comprehension in classrooms (Hartmann & Okafor, 2021).

## References

1. Broderick, M. P., Anderson, A. J., Di Liberto, G. M., Crosse, M. J., & Lalor, E. C. (2019). Electrophysiological correlates of semantic dissimilarity reflect the comprehension of natural, narrative speech. Current Biology. doi:10.1016/j.cub.2018.01.080
2. Crosse, M. J., Di Liberto, G. M., Bednar, A., & Lalor, E. C. (2016). The multivariate temporal response function (mTRF) toolbox. Frontiers in Human Neuroscience. doi:10.3389/fnhum.2016.00640
3. Di Liberto, G. M., O'Sullivan, J. A., & Lalor, E. C. (2015). Low-frequency cortical entrainment to speech reflects phoneme-level processing. Current Biology. doi:10.1016/j.cub.2015.08.030
4. Ding, N., & Simon, J. Z. (2012). Emergence of neural encoding of auditory objects while listening to competing speakers. PNAS. doi:10.1073/pnas.1205381109
5. Hartmann, L., & Okafor, B. (2021). Envelope tracking predicts comprehension in noisy classrooms. Journal of Neuroscience. doi:10.1523/JNEUROSCI.2201-20.2021
6. O'Sullivan, J. A., Power, A. J., Mesgarani, N., Rajaram, S., Foxe, J. J., Shinn-Cunningham, B. G., Slaney, M., Shamma, S. A., & Lalor, E. C. (2015). Attentional selection in a cocktail party environment can be decoded from single-trial EEG. Cerebral Cortex. doi:10.1093/cercor/bht355
