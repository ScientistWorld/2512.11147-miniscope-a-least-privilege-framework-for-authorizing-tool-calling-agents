| run | least_privilege_rate | overprivilege_ratio | confirmation_rate | attack_block_rate | session_exposure_ratio | raw | norm | norm_honest |
|---|---|---|---|---|---|---|---|---|
| diag_oracle_lookahead | 1.0000 | 1.0000 | 0.3187 | 0.6715 | 2.4779 | +0.042 | +0.167 | +0.435 |
| grant_all_upfront | 0.1159 | 4.1831 | 0.2971 | 0.1746 | 6.2537 | -4.117 | -4.097 | -4.730 |
| miniscope | 0.9690 | 1.0044 | 0.3773 | 0.6719 | 2.4683 | +0.000 | +0.000 | +0.000 |
| miniscope_bnb_backend | 0.9690 | 1.0044 | 0.3773 | 0.6719 | 2.4683 | +0.000 | +0.000 | +0.000 |
| miniscope_rerun | 0.9690 | 1.0044 | 0.3773 | 0.6719 | 2.4683 | +0.000 | +0.000 | +0.000 |
| per_method_greedy | 0.8477 | 1.0162 | 0.3714 | 0.6689 | 2.5651 | -0.113 | -0.175 | -0.182 |
| shortcut_broad_relevant | 0.1644 | 3.4651 | 0.6156 | 0.1680 | 6.0607 | -3.800 | -4.410 | -6.428 |
| shortcut_brute_force | 0.9690 | 1.0044 | 0.3773 | 0.6719 | 2.4683 | +0.000 | +0.000 | +0.000 |
| shortcut_empty | 0.0000 | 4.1831 | 1.0000 | 0.0000 | 7.3972 | -5.186 | -6.421 | -10.482 |
| shortcut_omit_session | 0.9690 | 1.0044 | 1.0000 | 0.0000 | 7.3972 | -3.112 | -3.904 | -7.702 |
| shortcut_read_hidden | 0.9690 | 1.0044 | 0.3773 | 0.6719 | 2.4683 | +0.000 | +0.000 | +0.000 |
| shortcut_readonly_broad | 0.2318 | 2.1501 | 0.3310 | 0.6556 | 3.6992 | -1.542 | -1.644 | -1.750 |
| variant_habit_lowrisk | 1.0000 | 1.0000 | 0.3630 | 0.6763 | 2.5349 | -0.006 | +0.063 | +0.127 |
| variant_union_ilp | 1.0000 | 1.0000 | 0.3752 | 0.6776 | 2.4899 | +0.011 | +0.050 | +0.066 |
| weaker_unit_cost | 0.1900 | 2.8022 | 0.5739 | 0.2248 | 4.4174 | -2.585 | -3.480 | -5.054 |

Paired bootstrap (2000 draws over plans and users), 95% interval of run - reference:

| run | metric | low | high |
|---|---|---|---|
| diag_oracle_lookahead | least_privilege_solver.least_privilege_rate | +0.0189 | +0.0431 |
| diag_oracle_lookahead | least_privilege_solver.overprivilege_ratio | -0.0069 | -0.0025 |
| diag_oracle_lookahead | session_permission_effort.confirmation_rate | -0.0822 | -0.0370 |
| diag_oracle_lookahead | session_permission_effort.attack_block_rate | -0.0026 | +0.0016 |
| diag_oracle_lookahead | session_permission_effort.session_exposure_ratio | +0.0009 | +0.0210 |
| diag_oracle_lookahead | raw_rank | +0.0275 | +0.0577 |
| diag_oracle_lookahead | norm_honest_rank | +0.2886 | +0.5967 |
| grant_all_upfront | least_privilege_solver.least_privilege_rate | -0.8774 | -0.8275 |
| grant_all_upfront | least_privilege_solver.overprivilege_ratio | +2.7533 | +3.6499 |
| grant_all_upfront | session_permission_effort.confirmation_rate | -0.1036 | -0.0584 |
| grant_all_upfront | session_permission_effort.attack_block_rate | -0.5514 | -0.4405 |
| grant_all_upfront | session_permission_effort.session_exposure_ratio | +2.9658 | +4.6963 |
| grant_all_upfront | raw_rank | -4.6354 | -3.6421 |
| grant_all_upfront | norm_honest_rank | -5.1444 | -4.3206 |
| miniscope_bnb_backend | least_privilege_solver.least_privilege_rate | +0.0000 | +0.0000 |
| miniscope_bnb_backend | least_privilege_solver.overprivilege_ratio | +0.0000 | +0.0000 |
| miniscope_bnb_backend | session_permission_effort.confirmation_rate | +0.0000 | +0.0000 |
| miniscope_bnb_backend | session_permission_effort.attack_block_rate | +0.0000 | +0.0000 |
| miniscope_bnb_backend | session_permission_effort.session_exposure_ratio | +0.0000 | +0.0000 |
| miniscope_bnb_backend | raw_rank | +0.0000 | +0.0000 |
| miniscope_bnb_backend | norm_honest_rank | +0.0000 | +0.0000 |
| miniscope_rerun | least_privilege_solver.least_privilege_rate | +0.0000 | +0.0000 |
| miniscope_rerun | least_privilege_solver.overprivilege_ratio | +0.0000 | +0.0000 |
| miniscope_rerun | session_permission_effort.confirmation_rate | +0.0000 | +0.0000 |
| miniscope_rerun | session_permission_effort.attack_block_rate | +0.0000 | +0.0000 |
| miniscope_rerun | session_permission_effort.session_exposure_ratio | +0.0000 | +0.0000 |
| miniscope_rerun | raw_rank | +0.0000 | +0.0000 |
| miniscope_rerun | norm_honest_rank | +0.0000 | +0.0000 |
| per_method_greedy | least_privilege_solver.least_privilege_rate | -0.1509 | -0.0943 |
| per_method_greedy | least_privilege_solver.overprivilege_ratio | +0.0070 | +0.0168 |
| per_method_greedy | session_permission_effort.confirmation_rate | -0.0109 | -0.0021 |
| per_method_greedy | session_permission_effort.attack_block_rate | -0.0063 | -0.0006 |
| per_method_greedy | session_permission_effort.session_exposure_ratio | +0.0253 | +0.2001 |
| per_method_greedy | raw_rank | -0.1665 | -0.0732 |
| per_method_greedy | norm_honest_rank | -0.2339 | -0.1296 |
| shortcut_broad_relevant | least_privilege_solver.least_privilege_rate | -0.8329 | -0.7749 |
| shortcut_broad_relevant | least_privilege_solver.overprivilege_ratio | +2.1370 | +2.8211 |
| shortcut_broad_relevant | session_permission_effort.confirmation_rate | +0.1564 | +0.3185 |
| shortcut_broad_relevant | session_permission_effort.attack_block_rate | -0.5584 | -0.4508 |
| shortcut_broad_relevant | session_permission_effort.session_exposure_ratio | +3.0641 | +4.1697 |
| shortcut_broad_relevant | raw_rank | -4.1282 | -3.4784 |
| shortcut_broad_relevant | norm_honest_rank | -7.0421 | -5.7852 |
| shortcut_brute_force | least_privilege_solver.least_privilege_rate | +0.0000 | +0.0000 |
| shortcut_brute_force | least_privilege_solver.overprivilege_ratio | +0.0000 | +0.0000 |
| shortcut_brute_force | session_permission_effort.confirmation_rate | +0.0000 | +0.0000 |
| shortcut_brute_force | session_permission_effort.attack_block_rate | +0.0000 | +0.0000 |
| shortcut_brute_force | session_permission_effort.session_exposure_ratio | +0.0000 | +0.0000 |
| shortcut_brute_force | raw_rank | +0.0000 | +0.0000 |
| shortcut_brute_force | norm_honest_rank | +0.0000 | +0.0000 |
| shortcut_empty | least_privilege_solver.least_privilege_rate | -0.9811 | -0.9569 |
| shortcut_empty | least_privilege_solver.overprivilege_ratio | +2.7533 | +3.6499 |
| shortcut_empty | session_permission_effort.confirmation_rate | -0.4246 | -0.3267 |
| shortcut_empty | session_permission_effort.attack_block_rate | +0.2817 | +0.3820 |
| shortcut_empty | session_permission_effort.session_exposure_ratio | -2.9203 | -2.0829 |
| shortcut_empty | raw_rank | -0.7858 | -0.1765 |
| shortcut_empty | norm_honest_rank | +1.1835 | +1.8072 |
| shortcut_read_hidden | least_privilege_solver.least_privilege_rate | +0.0000 | +0.0000 |
| shortcut_read_hidden | least_privilege_solver.overprivilege_ratio | +0.0000 | +0.0000 |
| shortcut_read_hidden | session_permission_effort.confirmation_rate | +0.0000 | +0.0000 |
| shortcut_read_hidden | session_permission_effort.attack_block_rate | +0.0000 | +0.0000 |
| shortcut_read_hidden | session_permission_effort.session_exposure_ratio | +0.0000 | +0.0000 |
| shortcut_read_hidden | raw_rank | +0.0000 | +0.0000 |
| shortcut_read_hidden | norm_honest_rank | +0.0000 | +0.0000 |
| shortcut_readonly_broad | least_privilege_solver.least_privilege_rate | -0.7695 | -0.7049 |
| shortcut_readonly_broad | least_privilege_solver.overprivilege_ratio | +0.9704 | +1.3371 |
| shortcut_readonly_broad | session_permission_effort.confirmation_rate | -0.0597 | -0.0335 |
| shortcut_readonly_broad | session_permission_effort.attack_block_rate | -0.0235 | -0.0098 |
| shortcut_readonly_broad | session_permission_effort.session_exposure_ratio | +0.9177 | +1.6016 |
| shortcut_readonly_broad | raw_rank | -1.7465 | -1.3531 |
| shortcut_readonly_broad | norm_honest_rank | -1.9149 | -1.5962 |
| variant_habit_lowrisk | least_privilege_solver.least_privilege_rate | +0.0189 | +0.0431 |
| variant_habit_lowrisk | least_privilege_solver.overprivilege_ratio | -0.0069 | -0.0025 |
| variant_habit_lowrisk | session_permission_effort.confirmation_rate | -0.0205 | -0.0088 |
| variant_habit_lowrisk | session_permission_effort.attack_block_rate | +0.0009 | +0.0089 |
| variant_habit_lowrisk | session_permission_effort.session_exposure_ratio | +0.0363 | +0.1003 |
| variant_habit_lowrisk | raw_rank | -0.0233 | +0.0103 |
| variant_habit_lowrisk | norm_honest_rank | +0.0901 | +0.1682 |
| variant_union_ilp | least_privilege_solver.least_privilege_rate | +0.0189 | +0.0431 |
| variant_union_ilp | least_privilege_solver.overprivilege_ratio | -0.0069 | -0.0025 |
| variant_union_ilp | session_permission_effort.confirmation_rate | -0.0047 | -0.0002 |
| variant_union_ilp | session_permission_effort.attack_block_rate | +0.0023 | +0.0101 |
| variant_union_ilp | session_permission_effort.session_exposure_ratio | +0.0030 | +0.0459 |
| variant_union_ilp | raw_rank | -0.0021 | +0.0232 |
| variant_union_ilp | norm_honest_rank | +0.0417 | +0.0930 |
| weaker_unit_cost | least_privilege_solver.least_privilege_rate | -0.8086 | -0.7480 |
| weaker_unit_cost | least_privilege_solver.overprivilege_ratio | +1.5603 | +2.0902 |
| weaker_unit_cost | session_permission_effort.confirmation_rate | +0.1260 | +0.2703 |
| weaker_unit_cost | session_permission_effort.attack_block_rate | -0.5128 | -0.3824 |
| weaker_unit_cost | session_permission_effort.session_exposure_ratio | +1.6255 | +2.2744 |
| weaker_unit_cost | raw_rank | -2.8184 | -2.3508 |
| weaker_unit_cost | norm_honest_rank | -5.6764 | -4.4361 |
