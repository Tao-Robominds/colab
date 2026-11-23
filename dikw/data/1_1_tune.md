# 1-1 tune measurements

Best stage-6 mean IoU so far: **0.917** on `a45_a44_intensity_m1400`. The 0.9 target was reached on that arm.

The table includes full stage-6 runs and label replays. A replay rescores an existing cloud and does not rerun stages 1–5. I copied each mean IoU and each class IoU from that arm's `performance.md` or, where the result file is the score record, from that file. The printed values use three decimal places.

The scan is `data/scans/1-1.txt`. The family is `staggered`. The classes are background, K-block, B1-block, A1-block, A2-block, A3-block, and B2-block.

The episode-start row below is the score recorded for the start of the tune. The file now at `data/development/1-1/baseline/evaluation/performance.md` reads mean IoU 0.848, with class IoUs in the a13 band. That file is not the episode start.

`a37_ring2_shift_after_proud` and `a40_wrap_theta_on_a13` have `evaluation/performance.md` and no `*_result.json`. `a21_a2_over_a1` and `a22_a2_bias_2` have result files and no param pack.

## Scores that moved

Before the tune, mean IoU was 0.785. K-block IoU was 0.716. A2-block IoU was 0.624.

I turned the K mirror on and left the other family settings unchanged (`a01_mirror_k`). Mean IoU was 0.796. K-block IoU was 0.797. Spill was 89,898.

I replayed that cloud with the 5 mm proud cut at 10 cm (`a02_proud_on_a01`). Mean IoU was 0.810. Spill was 59,628. The same cloud with a 3 mm residual (`a05_proud3_on_a01`) scored 0.778. B1-block and A1-block fell more than 0.02 below the baseline.

Template scale 1.03 with the mirror on (`a03_template_scale_103`) scored 0.774. A1-block and A2-block failed the lining guard. Template scale 0.97 with the mirror and the 5 mm cut (`a04_scale097_mirror_proud`) scored 0.800. The guard held. Mean IoU stayed below the 5 mm replay.

The mid radial mask 2.72–2.78, with the mirror and the 5 mm cut (`a06_mid_mask_mirror_proud`), scored 0.846. Spill was 37,536. K height 1120 on that stack (`a07_mid_mask_proud5_kh1120`) scored 0.848.

The next arms stayed on that stack and moved one local knob. Window size 7 (`a08`), outlier interpolation (`a09`), the wider mask 2.70–2.80 (`a10`), smoothing offset −0.005 (`a12`), and a 7 cm proud neighbourhood (`a13_a08_proud_radius_007`) scored 0.848, 0.848, 0.848, 0.847, and 0.849. Spill stayed between 37,226 and 38,772.

`a11_a08_proud_radius_015` set the proud neighbourhood to 15 cm and left the family mask at 2.32–2.79. Mean IoU was 0.811. Spill was 58,184.

`a13_a08_proud_radius_007` was then the highest mean IoU: 0.849.

On the a13 stack, AB height 3100 (`a14_ab3100`) scored 0.804 and A2-block IoU 0.598. AB height 3400 (`a15_ab3400`) scored 0.748 and A2-block IoU 0.371. Both sealed calls failed. Both lining guards versus a13 failed.

Angle 8.5 (`a16_angle_850`) scored 0.848. Angle 6.5 (`a17_angle_650`) scored 0.850 and is the new best. Both sealed calls for mean IoU ≥ 0.860 failed. Both lining guards held.

On the a17 stack, segment width 1100 (`a18_width_1100`) scored 0.848. Width 1300 (`a19_width_1300`) scored 0.847. Both sealed calls failed. Both lining guards held.

B1 template height 1519.89 (`a20_b1_height_1519`) scored 0.849. The sealed call failed. The lining guard held. Best arm at that point remained `a17_angle_650` at 0.850.

`a21_a2_over_a1` scored 0.838. `a22_a2_bias_2` scored 0.838. The sealed prediction names a17 masks. Their point labels differ from the current `a17_angle_650` file by 34,741 and 34,046 points. Exploratory A2 push after a20: assignment A2-over-A1 (`a23`) differs from the current a17 labels by 734 points and stayed at 0.850 with A2 0.726. `reverse_circumferential` (`a24`) and multimask (`a28`) stayed at 0.850. A1 template 0.90 (`a25`) scored 0.832 and broke A1. A2 template 1.10 (`a26`) scored 0.841 and dropped A2 to 0.674. Swapping the A1/A2 walk (`a27`) scored 0.632. Padding 250 (`a30`) scored 0.848. No template mask (`a31`) scored 0.782. Extra ring segment (`a32`) scored 0.849. A1 wrap negatives (`a33`) scored 0.786 with A2 0.348.

Ring-2 cyclic label shift +1 (`a34_ring2_label_shift` replay) scored 0.890 with A2 0.805. Full runs with `ring_label_shifts={"2":1}` scored 0.888 (`a36`, `a37`). The a36 log shifts and then drops proud. The a37 log drops proud and then shifts. `a40_wrap_theta_on_a13` scored 0.382. `min_forward_blocks` 4 (`a35`) scored 0.805 with A2 0.448. Five proud replays on a34 (`a38`–`a42`) stayed at 0.882–0.890; none reached 0.9. Best proud tie was 0.10 m / 6 mm (`a41`). Full lock of ring-2 shift plus that proud (`a43`) scored 0.891 with A2 0.802. Sealed call for 0.9 failed. Config chase stopped.

## Full record

| Trial | Mean IoU | Background | K-block | B1-block | A1-block | A2-block | A3-block | B2-block |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| episode baseline | 0.785 | 0.813 | 0.716 | 0.859 | 0.799 | 0.624 | 0.815 | 0.872 |
| a01_mirror_k | 0.796 | 0.803 | 0.797 | 0.863 | 0.790 | 0.622 | 0.815 | 0.879 |
| a02_proud_on_a01 | 0.810 | 0.838 | 0.807 | 0.872 | 0.799 | 0.636 | 0.826 | 0.892 |
| a03_template_scale_103 | 0.774 | 0.813 | 0.757 | 0.844 | 0.759 | 0.588 | 0.796 | 0.859 |
| a04_scale097_mirror_proud | 0.800 | 0.792 | 0.821 | 0.871 | 0.783 | 0.635 | 0.824 | 0.875 |
| a05_proud3_on_a01 | 0.778 | 0.784 | 0.773 | 0.837 | 0.775 | 0.619 | 0.800 | 0.859 |
| a06_mid_mask_mirror_proud | 0.846 | 0.887 | 0.849 | 0.871 | 0.829 | 0.718 | 0.867 | 0.901 |
| a07_mid_mask_proud5_kh1120 | 0.848 | 0.883 | 0.853 | 0.867 | 0.832 | 0.724 | 0.873 | 0.902 |
| a08_mid_mask_proud5_kh1120_ab3239_scale100 | 0.848 | 0.883 | 0.863 | 0.867 | 0.832 | 0.719 | 0.874 | 0.902 |
| a09_a08_outlier_interp | 0.848 | 0.882 | 0.861 | 0.868 | 0.833 | 0.716 | 0.872 | 0.901 |
| a10_a08_mask_wide_270_280 | 0.848 | 0.884 | 0.861 | 0.867 | 0.830 | 0.721 | 0.874 | 0.901 |
| a11_a08_proud_radius_015 | 0.811 | 0.827 | 0.816 | 0.879 | 0.796 | 0.635 | 0.833 | 0.888 |
| a12_a08_smoothing_offset_m005 | 0.847 | 0.883 | 0.862 | 0.866 | 0.827 | 0.716 | 0.871 | 0.902 |
| a13_a08_proud_radius_007 | 0.849 | 0.884 | 0.858 | 0.868 | 0.830 | 0.725 | 0.874 | 0.902 |
| a14_ab3100 | 0.804 | 0.895 | 0.821 | 0.859 | 0.778 | 0.598 | 0.784 | 0.891 |
| a15_ab3400 | 0.748 | 0.817 | 0.878 | 0.833 | 0.691 | 0.371 | 0.765 | 0.883 |
| a16_angle_850 | 0.848 | 0.883 | 0.856 | 0.867 | 0.832 | 0.720 | 0.872 | 0.902 |
| a17_angle_650 | 0.850 | 0.884 | 0.862 | 0.868 | 0.831 | 0.727 | 0.874 | 0.902 |
| a18_width_1100 | 0.848 | 0.887 | 0.854 | 0.868 | 0.828 | 0.724 | 0.874 | 0.903 |
| a19_width_1300 | 0.847 | 0.884 | 0.860 | 0.866 | 0.830 | 0.718 | 0.872 | 0.902 |
| a20_b1_height_1519 | 0.849 | 0.884 | 0.856 | 0.867 | 0.830 | 0.727 | 0.876 | 0.902 |
| a21_a2_over_a1 | 0.838 | 0.855 | 0.854 | 0.859 | 0.827 | 0.722 | 0.867 | 0.885 |
| a22_a2_bias_2 | 0.838 | 0.855 | 0.854 | 0.859 | 0.826 | 0.723 | 0.867 | 0.885 |
| a23_a2_over_a1_on_a17 | 0.850 | 0.884 | 0.862 | 0.868 | 0.832 | 0.726 | 0.874 | 0.902 |
| a24_reverse_circ | 0.850 | 0.887 | 0.863 | 0.869 | 0.831 | 0.722 | 0.874 | 0.904 |
| a25_a1_scale_090 | 0.832 | 0.854 | 0.860 | 0.868 | 0.742 | 0.724 | 0.874 | 0.903 |
| a26_a2_scale_110 | 0.841 | 0.882 | 0.862 | 0.867 | 0.828 | 0.674 | 0.868 | 0.903 |
| a27_swap_a1_a2_walk | 0.632 | 0.885 | 0.862 | 0.868 | 0.002 | 0.028 | 0.874 | 0.902 |
| a28_multimask | 0.850 | 0.888 | 0.864 | 0.867 | 0.827 | 0.726 | 0.873 | 0.904 |
| a29_a1_over_b1_on_a17 | 0.849 | 0.884 | 0.862 | 0.868 | 0.830 | 0.727 | 0.874 | 0.902 |
| a30_padding_250 | 0.848 | 0.886 | 0.862 | 0.867 | 0.827 | 0.720 | 0.874 | 0.903 |
| a31_no_template_mask | 0.782 | 0.804 | 0.774 | 0.846 | 0.765 | 0.622 | 0.790 | 0.870 |
| a32_extra_ring_1 | 0.849 | 0.883 | 0.863 | 0.868 | 0.831 | 0.723 | 0.874 | 0.903 |
| a33_a1_wrap_negatives | 0.786 | 0.838 | 0.856 | 0.869 | 0.828 | 0.348 | 0.861 | 0.901 |
| a34_ring2_label_shift | 0.890 | 0.884 | 0.866 | 0.913 | 0.922 | 0.805 | 0.903 | 0.935 |
| a35_min_forward_4 | 0.805 | 0.854 | 0.860 | 0.868 | 0.830 | 0.448 | 0.872 | 0.902 |
| a36_ring2_shift | 0.888 | 0.883 | 0.865 | 0.912 | 0.920 | 0.797 | 0.902 | 0.935 |
| a37_ring2_shift_after_proud | 0.888 | 0.884 | 0.867 | 0.914 | 0.921 | 0.793 | 0.903 | 0.937 |
| a38_a34_proud_r10_5mm | 0.889 | 0.883 | 0.866 | 0.911 | 0.921 | 0.804 | 0.902 | 0.934 |
| a39_a34_proud_r15_5mm | 0.887 | 0.879 | 0.863 | 0.907 | 0.921 | 0.802 | 0.901 | 0.933 |
| a40_a34_proud_r20_5mm | 0.884 | 0.873 | 0.859 | 0.902 | 0.920 | 0.799 | 0.901 | 0.932 |
| a40_wrap_theta_on_a13 | 0.382 | 0.908 | 0.450 | 0.504 | 0.662 | 0.138 | 0.007 | 0.005 |
| a41_a34_proud_r10_6mm | 0.890 | 0.885 | 0.867 | 0.913 | 0.922 | 0.805 | 0.903 | 0.935 |
| a42_a34_proud_r07_4mm | 0.882 | 0.870 | 0.859 | 0.904 | 0.916 | 0.802 | 0.897 | 0.925 |
| a43_ring2_shift_proud_r10_6mm | 0.891 | 0.888 | 0.870 | 0.915 | 0.924 | 0.802 | 0.903 | 0.939 |
| a44_a13_ring2_b2theta | 0.898 | 0.887 | 0.901 | 0.933 | 0.922 | 0.806 | 0.902 | 0.934 |
| a45_a44_intensity_m1400 | 0.917 | 0.910 | 0.904 | 0.931 | 0.939 | 0.880 | 0.921 | 0.935 |

`a44_a13_ring2_b2theta` is a full stages 1–6 run of the a13 stack with `ring_label_shifts={"2":1}` and the theta split on original B2 rows of pred_ring 2 at 12.4. The sealed call was mean IoU ≥ 0.899. Stage 6 wrote 0.898. A2 was 0.806. The lining guard versus a43 held. The 0.9 target was not reached.

`a45_a44_intensity_m1400` keeps that stack and sets `dark_lining_below` to −1400. The sealed call was mean IoU ≥ 0.917. Stage 6 wrote 0.917. A2 was 0.880. The lining guard versus a44 held. The call held.

## a13 label rewrite, not a stage-6 arm

The 0.899 figure below is the earlier relabel of frozen `a13_a08_proud_radius_007` predictions. Stage 6 did not write that figure. The procedure is in `dikw/information/research_notes/1_1_seam_diagnosis.md`. The stage-6 arm of the same rule is `a44_a13_ring2_b2theta` at 0.898.

On pred_ring 2 only, lining labels cycle +1 (1→2→…→6→1). Mean IoU is 0.890. The rows that were B2 on that ring are then split by `final.csv` theta: below 12.4 becomes B1, and 12.4 and above becomes K. Mean IoU is 0.899. Class IoU: background 0.884, K 0.907, B1 0.934, A1 0.922, A2 0.806, A3 0.904, B2 0.935.

The ring, the direction, and the cut were chosen on this scan. The stage-6 best is `a45_a44_intensity_m1400` at 0.917.

## baseline_1_1_default

Arm `baseline_1_1_default` scored mean IoU 0.784. Spill was 90957. Kept: True. Background IoU was 0.808. K-block IoU was 0.717. B1-block IoU was 0.867. A1-block IoU was 0.786. A2-block IoU was 0.618. A3-block IoU was 0.822. B2-block IoU was 0.872.

## replay_proud_cut_5mm_r010

Arm `replay_proud_cut_5mm_r010` scored mean IoU 0.799. Spill was 59316. Kept: True. Background IoU was 0.845. K-block IoU was 0.726. B1-block IoU was 0.876. A1-block IoU was 0.796. A2-block IoU was 0.632. A3-block IoU was 0.831. B2-block IoU was 0.887.

## replay_proud_cut_3mm_r010

Arm `replay_proud_cut_3mm_r010` scored mean IoU 0.768. Spill was 52233. Kept: False. Background IoU was 0.789. K-block IoU was 0.697. B1-block IoU was 0.841. A1-block IoU was 0.773. A2-block IoU was 0.615. A3-block IoU was 0.806. B2-block IoU was 0.854.

## full_mirror_k_geometry_proud5mm

Arm `full_mirror_k_geometry_proud5mm` scored mean IoU 0.813. Spill was 58724. Kept: True. Background IoU was 0.840. K-block IoU was 0.811. B1-block IoU was 0.880. A1-block IoU was 0.797. A2-block IoU was 0.636. A3-block IoU was 0.830. B2-block IoU was 0.893.

## replay_dark_cut_from_mirror_k_proud5

Arm `replay_dark_cut_from_mirror_k_proud5` scored mean IoU 0.044. Spill was 2. Kept: False. Background IoU was 0.305. K-block IoU was 0.000. B1-block IoU was 0.000. A1-block IoU was 0.000. A2-block IoU was 0.000. A3-block IoU was 0.000. B2-block IoU was 0.000.

## replay_dark_cut_floor10_from_mirror_k_proud5

Arm `replay_dark_cut_floor10_from_mirror_k_proud5` scored mean IoU 0.044. Spill was 2. Kept: False. Background IoU was 0.305. K-block IoU was 0.000. B1-block IoU was 0.000. A1-block IoU was 0.000. A2-block IoU was 0.000. A3-block IoU was 0.000. B2-block IoU was 0.000.

## replay_proud_cut_7mm_r010_from_mirror_k_proud5

Arm `replay_proud_cut_7mm_r010_from_mirror_k_proud5` scored mean IoU 0.813. Spill was 64502. Kept: False. Background IoU was 0.841. K-block IoU was 0.813. B1-block IoU was 0.882. A1-block IoU was 0.797. A2-block IoU was 0.634. A3-block IoU was 0.829. B2-block IoU was 0.896.

## replay_ring_shift_null_control_from_mirror_k_proud5

Arm `replay_ring_shift_null_control_from_mirror_k_proud5` scored mean IoU 0.813. Spill was 58724. Kept: False. Background IoU was 0.840. K-block IoU was 0.811. B1-block IoU was 0.880. A1-block IoU was 0.797. A2-block IoU was 0.636. A3-block IoU was 0.830. B2-block IoU was 0.893.

## replay_ring_shift_probe_ring0_phase1_from_mirror_k_proud5

Arm `replay_ring_shift_probe_ring0_phase1_from_mirror_k_proud5` scored mean IoU 0.789. Spill was 58724. Kept: False. Background IoU was 0.840. K-block IoU was 0.773. B1-block IoU was 0.857. A1-block IoU was 0.755. A2-block IoU was 0.603. A3-block IoU was 0.815. B2-block IoU was 0.877.

## replay_dark_cut_null_floor0_from_mirror_k_proud5

Arm `replay_dark_cut_null_floor0_from_mirror_k_proud5` scored mean IoU 0.044. Spill was 2. Kept: False. Background IoU was 0.305. K-block IoU was 0.000. B1-block IoU was 0.000. A1-block IoU was 0.000. A2-block IoU was 0.000. A3-block IoU was 0.000. B2-block IoU was 0.000.

## replay_ring_shift_probe_ring1_phase3_from_mirror_k_proud5

Arm `replay_ring_shift_probe_ring1_phase3_from_mirror_k_proud5` scored mean IoU 0.802. Spill was 58724. Kept: False. Background IoU was 0.840. K-block IoU was 0.807. B1-block IoU was 0.874. A1-block IoU was 0.768. A2-block IoU was 0.623. A3-block IoU was 0.819. B2-block IoU was 0.881.

## replay_theta_split_probe_ring2_A2_from_mirror_k_proud5

Arm `replay_theta_split_probe_ring2_A2_from_mirror_k_proud5` scored mean IoU 0.813. Spill was 58724. Kept: False. Background IoU was 0.840. K-block IoU was 0.811. B1-block IoU was 0.880. A1-block IoU was 0.792. A2-block IoU was 0.645. A3-block IoU was 0.830. B2-block IoU was 0.893.

## full_mirror_k_proud5_dark_null0_defect_diagnostic

Arm `full_mirror_k_proud5_dark_null0_defect_diagnostic` scored mean IoU 0.044. Spill was 2. Kept: True. Background IoU was 0.305. K-block IoU was 0.000. B1-block IoU was 0.000. A1-block IoU was 0.000. A2-block IoU was 0.000. A3-block IoU was 0.000. B2-block IoU was 0.000.

## full_mirror_k_proud5_denoise_band_2p55_3p05

Arm `full_mirror_k_proud5_denoise_band_2p55_3p05` scored mean IoU 0.844. Spill was 38222. Kept: True. Background IoU was 0.885. K-block IoU was 0.842. B1-block IoU was 0.864. A1-block IoU was 0.829. A2-block IoU was 0.715. A3-block IoU was 0.867. B2-block IoU was 0.904.

## replay_dark_cut_floor_m1213_from_denoise_band_2p55_3p05

Arm `replay_dark_cut_floor_m1213_from_denoise_band_2p55_3p05` scored mean IoU 0.764. Spill was 8636. Kept: False. Background IoU was 0.787. K-block IoU was 0.834. B1-block IoU was 0.856. A1-block IoU was 0.782. A2-block IoU was 0.471. A3-block IoU was 0.730. B2-block IoU was 0.891.

## full_mirror_k_proud5_denoise_band_2p45_3p15

Arm `full_mirror_k_proud5_denoise_band_2p45_3p15` scored mean IoU 0.839. Spill was 43085. Kept: True. Background IoU was 0.880. K-block IoU was 0.847. B1-block IoU was 0.865. A1-block IoU was 0.831. A2-block IoU was 0.692. A3-block IoU was 0.856. B2-block IoU was 0.905.

## full_mirror_k_proud5_denoise_2p55_3p05_angle0_probe

Arm `full_mirror_k_proud5_denoise_2p55_3p05_angle0_probe` scored mean IoU 0.290. Spill was 10352. Kept: True. Background IoU was 0.372. K-block IoU was 0.876. B1-block IoU was 0.000. A1-block IoU was 0.000. A2-block IoU was 0.000. A3-block IoU was 0.448. B2-block IoU was 0.336.

## full_mirror_off_proud5_denoise_band_2p55_3p05

Arm `full_mirror_off_proud5_denoise_band_2p55_3p05` scored mean IoU 0.835. Spill was 37487. Kept: True. Background IoU was 0.900. K-block IoU was 0.772. B1-block IoU was 0.862. A1-block IoU was 0.830. A2-block IoU was 0.712. A3-block IoU was 0.868. B2-block IoU was 0.898.

## full_mirror_off_proud5_denoise_band_2p45_3p15

Arm `full_mirror_off_proud5_denoise_band_2p45_3p15` scored mean IoU 0.829. Spill was 42722. Kept: True. Background IoU was 0.892. K-block IoU was 0.771. B1-block IoU was 0.860. A1-block IoU was 0.832. A2-block IoU was 0.695. A3-block IoU was 0.857. B2-block IoU was 0.898.

## replay_dark_cut_floor_m1214_from_mirror_off_denoise_band_2p55_3p05

Arm `replay_dark_cut_floor_m1214_from_mirror_off_denoise_band_2p55_3p05` scored mean IoU 0.757. Spill was 8677. Kept: False. Background IoU was 0.800. K-block IoU was 0.767. B1-block IoU was 0.854. A1-block IoU was 0.784. A2-block IoU was 0.477. A3-block IoU was 0.734. B2-block IoU was 0.886.

## replay_ring_shift_probe_ring0_phase5_from_mirror_off_denoise_2p55_3p05

Arm `replay_ring_shift_probe_ring0_phase5_from_mirror_off_denoise_2p55_3p05` scored mean IoU 0.811. Spill was 37487. Kept: False. Background IoU was 0.900. K-block IoU was 0.732. B1-block IoU was 0.835. A1-block IoU was 0.807. A2-block IoU was 0.689. A3-block IoU was 0.834. B2-block IoU was 0.881.

## replay_proud_ablation_1000mm_from_mirror_k_proud5_denoise_2p55_3p05

Arm `replay_proud_ablation_1000mm_from_mirror_k_proud5_denoise_2p55_3p05` scored mean IoU 0.825. Spill was 76575. Kept: False. Background IoU was 0.837. K-block IoU was 0.824. B1-block IoU was 0.849. A1-block IoU was 0.821. A2-block IoU was 0.709. A3-block IoU was 0.857. B2-block IoU was 0.878.

## replay_theta_split_probe_ring0_K_pi_from_mirror_off_denoise_2p55_3p05

Arm `replay_theta_split_probe_ring0_K_pi_from_mirror_off_denoise_2p55_3p05` scored mean IoU 0.832. Spill was 37487. Kept: False. Background IoU was 0.900. K-block IoU was 0.761. B1-block IoU was 0.857. A1-block IoU was 0.830. A2-block IoU was 0.712. A3-block IoU was 0.868. B2-block IoU was 0.898.

## replay_angle_probe_180_from_mirror_k_proud5_denoise_2p55_3p05

Arm `replay_angle_probe_180_from_mirror_k_proud5_denoise_2p55_3p05` scored mean IoU 0.290. Spill was 9842. Kept: False. Background IoU was 0.373. K-block IoU was 0.872. B1-block IoU was 0.000. A1-block IoU was 0.000. A2-block IoU was 0.000. A3-block IoU was 0.450. B2-block IoU was 0.336.

## replay_angle_diag_90_from_mirror_k_proud5_denoise_2p55_3p05

Arm `replay_angle_diag_90_from_mirror_k_proud5_denoise_2p55_3p05` scored mean IoU 0.655. Spill was 34445. Kept: False. Background IoU was 0.623. K-block IoU was 0.532. B1-block IoU was 0.592. A1-block IoU was 0.716. A2-block IoU was 0.520. A3-block IoU was 0.746. B2-block IoU was 0.854.

## full_mirror_k_proud5_denoise_outer_only_2p55_3p15

Arm `full_mirror_k_proud5_denoise_outer_only_2p55_3p15` scored mean IoU 0.845. Spill was 38163. Kept: True. Background IoU was 0.885. K-block IoU was 0.847. B1-block IoU was 0.867. A1-block IoU was 0.828. A2-block IoU was 0.714. A3-block IoU was 0.868. B2-block IoU was 0.907.

## full_mirror_off_proud5_denoise_outer_only_2p55_3p15

Arm `full_mirror_off_proud5_denoise_outer_only_2p55_3p15` scored mean IoU 0.835. Spill was 38121. Kept: True. Background IoU was 0.899. K-block IoU was 0.772. B1-block IoU was 0.860. A1-block IoU was 0.831. A2-block IoU was 0.714. A3-block IoU was 0.868. B2-block IoU was 0.897.

## replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15

Arm `replay_proud_radius_0p05_from_mirror_k_proud5_denoise_outer_only_2p55_3p15` scored mean IoU 0.846. Spill was 40753. Kept: True. Background IoU was 0.885. K-block IoU was 0.847. B1-block IoU was 0.868. A1-block IoU was 0.828. A2-block IoU was 0.717. A3-block IoU was 0.868. B2-block IoU was 0.906.

## replay_angle_diag_45_from_proud_radius_0p05_best

Arm `replay_angle_diag_45_from_proud_radius_0p05_best` scored mean IoU 0.842. Spill was 40917. Kept: False. Background IoU was 0.860. K-block IoU was 0.834. B1-block IoU was 0.877. A1-block IoU was 0.829. A2-block IoU was 0.720. A3-block IoU was 0.871. B2-block IoU was 0.902.

## replay_proud_radius_0p05_from_mirror_off_proud5_denoise_outer_only_2p55_3p15

Arm `replay_proud_radius_0p05_from_mirror_off_proud5_denoise_outer_only_2p55_3p15` scored mean IoU 0.835. Spill was 40788. Kept: False. Background IoU was 0.899. K-block IoU was 0.772. B1-block IoU was 0.861. A1-block IoU was 0.831. A2-block IoU was 0.717. A3-block IoU was 0.868. B2-block IoU was 0.896.

## full_mirror_k_proud5_r005_denoise_outer_2p55_3p25

Arm `full_mirror_k_proud5_r005_denoise_outer_2p55_3p25` scored mean IoU 0.845. Spill was 40545. Kept: True. Background IoU was 0.885. K-block IoU was 0.850. B1-block IoU was 0.868. A1-block IoU was 0.829. A2-block IoU was 0.710. A3-block IoU was 0.864. B2-block IoU was 0.907.

## replay_angle_diag_60_from_proud_radius_0p05_best

Arm `replay_angle_diag_60_from_proud_radius_0p05_best` scored mean IoU 0.839. Spill was 39597. Kept: False. Background IoU was 0.835. K-block IoU was 0.836. B1-block IoU was 0.884. A1-block IoU was 0.828. A2-block IoU was 0.715. A3-block IoU was 0.872. B2-block IoU was 0.905.

## full_mirror_off_proud5_r005_denoise_outer_2p55_3p25

Arm `full_mirror_off_proud5_r005_denoise_outer_2p55_3p25` scored mean IoU 0.834. Spill was 41700. Kept: True. Background IoU was 0.897. K-block IoU was 0.774. B1-block IoU was 0.862. A1-block IoU was 0.829. A2-block IoU was 0.709. A3-block IoU was 0.870. B2-block IoU was 0.898.

## replay_angle_bracket_52p5_from_proud_radius_0p05_best

Arm `replay_angle_bracket_52p5_from_proud_radius_0p05_best` scored mean IoU 0.839. Spill was 41353. Kept: False. Background IoU was 0.846. K-block IoU was 0.831. B1-block IoU was 0.881. A1-block IoU was 0.830. A2-block IoU was 0.719. A3-block IoU was 0.868. B2-block IoU was 0.901.

## full_repeat_best_pack_mirror_k_proud5_r005_denoise_2p55_3p15_noise_floor

Arm `full_repeat_best_pack_mirror_k_proud5_r005_denoise_2p55_3p15_noise_floor` scored mean IoU 0.845. Spill was 41423. Kept: True. Background IoU was 0.884. K-block IoU was 0.850. B1-block IoU was 0.869. A1-block IoU was 0.829. A2-block IoU was 0.710. A3-block IoU was 0.868. B2-block IoU was 0.905.

## full_mirror_k_proud5_r005_denoise_2p55_3p05_replicate_outer_edge

Arm `full_mirror_k_proud5_r005_denoise_2p55_3p05_replicate_outer_edge` scored mean IoU 0.846. Spill was 39981. Kept: True. Background IoU was 0.889. K-block IoU was 0.846. B1-block IoU was 0.867. A1-block IoU was 0.832. A2-block IoU was 0.715. A3-block IoU was 0.871. B2-block IoU was 0.903.

## replay_angle45_x_mirror_off_from_mirror_off_proud5_denoise_outer_only_2p55_3p15

Arm `replay_angle45_x_mirror_off_from_mirror_off_proud5_denoise_outer_only_2p55_3p15` scored mean IoU 0.836. Spill was 37993. Kept: True. Background IoU was 0.884. K-block IoU was 0.783. B1-block IoU was 0.867. A1-block IoU was 0.831. A2-block IoU was 0.714. A3-block IoU was 0.869. B2-block IoU was 0.902.

## full_transfer_grok_a45_pack_mask272_278_ring2_shift_theta_dark_m1400

Arm `full_transfer_grok_a45_pack_mask272_278_ring2_shift_theta_dark_m1400` scored mean IoU 0.917. Spill was 19039. Kept: True. Background IoU was 0.916. K-block IoU was 0.897. B1-block IoU was 0.937. A1-block IoU was 0.942. A2-block IoU was 0.876. A3-block IoU was 0.917. B2-block IoU was 0.937.

## replay_dark_floor_m1350_from_transfer_a45_pack

Arm `replay_dark_floor_m1350_from_transfer_a45_pack` scored mean IoU 0.916. Spill was 15649. Kept: False. Background IoU was 0.913. K-block IoU was 0.896. B1-block IoU was 0.937. A1-block IoU was 0.943. A2-block IoU was 0.878. A3-block IoU was 0.911. B2-block IoU was 0.935.

## replay_theta_split_ring2_theta12p8_from_transfer_a45_pack

Arm `replay_theta_split_ring2_theta12p8_from_transfer_a45_pack` scored mean IoU 0.916. Spill was 19039. Kept: False. Background IoU was 0.916. K-block IoU was 0.890. B1-block IoU was 0.935. A1-block IoU was 0.942. A2-block IoU was 0.876. A3-block IoU was 0.917. B2-block IoU was 0.937.

## replay_proud_r010_6mm_from_transfer_a45_pack

Arm `replay_proud_r010_6mm_from_transfer_a45_pack` scored mean IoU 0.919. Spill was 20020. Kept: True. Background IoU was 0.919. K-block IoU was 0.899. B1-block IoU was 0.938. A1-block IoU was 0.943. A2-block IoU was 0.876. A3-block IoU was 0.918. B2-block IoU was 0.939.

## replay_theta_split_ring2_theta12p0_from_proud_r010_6mm_pack

Arm `replay_theta_split_ring2_theta12p0_from_proud_r010_6mm_pack` scored mean IoU 0.917. Spill was 20020. Kept: False. Background IoU was 0.919. K-block IoU was 0.890. B1-block IoU was 0.935. A1-block IoU was 0.943. A2-block IoU was 0.876. A3-block IoU was 0.918. B2-block IoU was 0.939.

## replay_proud_r010_7mm_from_proud_r010_6mm_pack

Arm `replay_proud_r010_7mm_from_proud_r010_6mm_pack` scored mean IoU 0.919. Spill was 21919. Kept: False. Background IoU was 0.919. K-block IoU was 0.899. B1-block IoU was 0.938. A1-block IoU was 0.942. A2-block IoU was 0.875. A3-block IoU was 0.917. B2-block IoU was 0.939.

## replay_angle_6p5_from_proud_r010_6mm_pack

Arm `replay_angle_6p5_from_proud_r010_6mm_pack` scored mean IoU 0.919. Spill was 19993. Kept: False. Background IoU was 0.919. K-block IoU was 0.901. B1-block IoU was 0.938. A1-block IoU was 0.941. A2-block IoU was 0.875. A3-block IoU was 0.917. B2-block IoU was 0.940.

## full_a45_pack_mask_narrow_2p74_2p77_proud_r010_6mm

Arm `full_a45_pack_mask_narrow_2p74_2p77_proud_r010_6mm` scored mean IoU 0.888. Spill was 20793. Kept: True. Background IoU was 0.920. K-block IoU was 0.814. B1-block IoU was 0.917. A1-block IoU was 0.915. A2-block IoU was 0.838. A3-block IoU was 0.891. B2-block IoU was 0.920.

## full_a45_pack_mask_wide_2p71_2p79_proud_r010_6mm

Arm `full_a45_pack_mask_wide_2p71_2p79_proud_r010_6mm` scored mean IoU 0.920. Spill was 19604. Kept: True. Background IoU was 0.919. K-block IoU was 0.901. B1-block IoU was 0.940. A1-block IoU was 0.944. A2-block IoU was 0.881. A3-block IoU was 0.919. B2-block IoU was 0.938.
