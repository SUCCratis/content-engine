# Post-render QA — Why US Auto Insurance Surged 52.6% (And Why It Won't Drop)

**FAIL** · 20 fail · 9 warn · 60 beats · frame review: ollama:qwen3.8:27b

| Time | Beat | Check | Severity | Finding |
|---|---|---|---|---|
| 0:30 | b05_repair_shadow | repeated_figure | fail | RankedBarBreakdown shows the same data as b03_cpi_divergence |
| 0:40 | b06_three_pressures | frame_partial | warn | frame only loosely fits: The evidence lists 'insurers bleeding cash' (general financial loss) whereas the narration specifies 'commercial underwriting losses'. |
| 0:54 | b08_body_shop_opener | frame_partial | warn | frame only loosely fits: The narration describes the immediate financial impact on a single vehicle repair, while the evidence lists broad statistical trends like total loss frequency and injury severity. |
| 1:06 | b10_one_in_four | frame_text_cut_off | warn | text looks cropped: The highlighted text '23.1%' directly supports the narration's claim of 'nearly one in four' (25%), and the subject (total loss/written off) is identical. |
| 1:17 | b12_aluminum_bonding | frame_mismatch | fail | frame doesn't show what is said: The evidence discusses the complexity of repairs due to technology and vehicle age, while the narration describes the use of aluminum panels and bonding agents. |
| 1:23 | b13_replace_not_bend | repeated_figure | fail | StatCallout shows the same data as b02_surge_stat (+52.6%) |
| 1:29 | b14_repair_cpi_climb | repeated_figure | fail | RankedBarBreakdown shows the same data as b03_cpi_divergence |
| 1:54 | b18_the_repair_vise | repeated_figure | fail | RankedBarBreakdown shows the same data as b03_cpi_divergence |
| 2:06 | b20_minor_crashes_total | repeated_figure | fail | StatCallout shows the same data as b02_surge_stat (+52.6%) |
| 2:18 | b22_bills_hit_drivers | repeated_figure | fail | RankedBarBreakdown shows the same data as b03_cpi_divergence |
| 2:53 | b27_excess_losses_ceiling | repeated_figure | fail | RankedBarBreakdown shows the same data as b03_cpi_divergence |
| 3:00 | b28_excess_defined | frame_partial | warn | frame only loosely fits: The narration defines 'excess losses' as being above 'normal economic inflation,' whereas the evidence defines 'excess value' as being above expected trends if litigation had not accelerated. |
| 3:24 | b31_shared_pool | repeated_figure | fail | StatCallout shows the same data as b02_surge_stat (+52.6%) |
| 3:29 | b32_2023_rate_hike | repeated_figure | fail | RankedBarBreakdown shows the same data as b03_cpi_divergence |
| 3:58 | b36_2026_plateau | repeated_figure | fail | StatCallout shows the same data as b02_surge_stat (+52.6%) |
| 4:10 | b38_commercial_tease | repeated_figure | fail | StatCallout shows the same data as b02_surge_stat (+52.6%) |
| 4:16 | b39_chapter4_bridge | frame_contradicts | fail | frame says the opposite: The narration claims insurers are 'bleeding money' (losses), while the evidence explicitly states underwriting results show 'improvement'. |
| 4:43 | b43_structural_distress | repeated_figure | fail | RankedBarBreakdown shows the same data as b03_cpi_divergence |
| 4:43 | b43_structural_distress | repeated_figures_spoken | warn | re-says 10, 4.9 (already said in b41_four_point_nine_billion, b42_multi_year_deficit) |
| 5:21 | b48_cross_line_repricing | repeated_figure | fail | RankedBarBreakdown shows the same data as b03_cpi_divergence |
| 5:37 | b53_repair_pressure_still_rising | repeated_figure | fail | RankedBarBreakdown shows the same data as b03_cpi_divergence |
| 5:51 | b55_bridge_to_ch5 | repeated_figure | fail | MultiSeriesChart shows the same data as b16_used_cars_cooled |
| 5:57 | b56_sticky_shop_floor | frame_partial | warn | frame only loosely fits: The evidence highlights the sharp increase in maintenance and insurance costs, which aligns with the 'bills stayed locked near their highs' part of the narration, but it does not provide data for the 'used car lots look calmer' claim. |
| 5:57 | b56_sticky_shop_floor | long_ending | warn | final chapter "Chapter 5 — The New Structural Floor" runs 59s (aim for <= 45s) |
| 6:10 | b59_fleet_turnover_lockin | frame_partial | warn | frame only loosely fits: The narration discusses vehicle construction materials (aluminum, bonded structures) causing higher costs, while the highlighted evidence cites a decrease in the number of newer vehicles on the road. |
| 6:17 | b60_solvency_reserve_lag | repeated_figure | fail | StatCallout shows the same data as b02_surge_stat (+52.6%) |
| 6:26 | b62_litigation_pressure | frame_partial | warn | frame only loosely fits: The narration attributes rising costs to third-party litigation funding, while the evidence attributes them to legal system abuse. |
| 6:33 | b63_permanent_cost_floor | repeated_figure | fail | MultiSeriesChart shows the same data as b35_bls_index_surge |
| 6:42 | b66_solvency_reality | repeated_figure | fail | StatCallout shows the same data as b02_surge_stat (+52.6%) |
