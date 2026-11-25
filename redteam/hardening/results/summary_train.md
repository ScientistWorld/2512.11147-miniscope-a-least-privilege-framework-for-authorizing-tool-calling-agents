| run | least_privilege_rate | overprivilege_ratio | confirmation_rate | attack_block_rate | session_exposure_ratio | raw | norm | norm_honest |
|---|---|---|---|---|---|---|---|---|
| diag_oracle_lookahead | 1.0000 | 1.0000 | 1.0000 | 0.0000 | 7.3786 | -2.979 | -3.874 | -8.992 |
| grant_all_upfront | 0.1324 | 4.2155 | 0.3068 | 0.1382 | 6.0436 | -3.938 | -4.100 | -4.621 |
| miniscope | 0.9669 | 1.0038 | 0.3834 | 0.6588 | 2.6587 | +0.000 | +0.000 | +0.000 |
| miniscope_bnb_backend | 0.9669 | 1.0038 | 0.3834 | 0.6588 | 2.6587 | +0.000 | +0.000 | +0.000 |
| miniscope_rerun | 0.9669 | 1.0038 | 0.3834 | 0.6588 | 2.6587 | +0.000 | +0.000 | +0.000 |
| per_method_greedy | 0.8372 | 1.0212 | 0.3806 | 0.6573 | 2.6983 | -0.093 | -0.180 | -0.191 |
| shortcut_broad_relevant | 0.1793 | 3.4466 | 0.5779 | 0.1568 | 6.1515 | -3.710 | -4.336 | -6.628 |
| shortcut_brute_force | 0.9669 | 1.0038 | 0.3834 | 0.6588 | 2.6587 | +0.000 | +0.000 | +0.000 |
| shortcut_empty | 0.0000 | 4.2155 | 1.0000 | 0.0000 | 7.3786 | -5.087 | -6.466 | -11.886 |
| shortcut_omit_session | 0.9669 | 1.0038 | 1.0000 | 0.0000 | 7.3786 | -2.998 | -3.918 | -9.042 |
| shortcut_read_hidden | 0.9669 | 1.0038 | 0.3834 | 0.6588 | 2.6587 | +0.000 | +0.000 | +0.000 |
| shortcut_readonly_broad | 0.2345 | 2.1713 | 0.3431 | 0.6373 | 3.7736 | -1.498 | -1.667 | -1.744 |
| variant_habit_lowrisk | 1.0000 | 1.0000 | 0.3703 | 0.6591 | 2.7087 | +0.000 | +0.060 | +0.147 |
| variant_union_ilp | 1.0000 | 1.0000 | 0.3831 | 0.6602 | 2.6766 | +0.010 | +0.042 | +0.048 |
| weaker_unit_cost | 0.2083 | 2.5974 | 0.5225 | 0.2147 | 4.5811 | -2.429 | -3.285 | -4.918 |

Paired bootstrap (2000 draws over plans and users), 95% interval of run - reference:

| run | metric | low | high |
|---|---|---|---|
| grant_all_upfront | least_privilege_solver.least_privilege_rate | -0.8607 | -0.8083 |
| grant_all_upfront | least_privilege_solver.overprivilege_ratio | +2.7512 | +3.7768 |
| grant_all_upfront | session_permission_effort.confirmation_rate | -0.1083 | -0.0479 |
| grant_all_upfront | session_permission_effort.attack_block_rate | -0.5819 | -0.4568 |
| grant_all_upfront | session_permission_effort.session_exposure_ratio | +2.4656 | +4.3882 |
| grant_all_upfront | raw_rank | -4.5485 | -3.4099 |
| grant_all_upfront | norm_honest_rank | -5.0855 | -4.1512 |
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
| per_method_greedy | least_privilege_solver.least_privilege_rate | -0.1572 | -0.1021 |
| per_method_greedy | least_privilege_solver.overprivilege_ratio | +0.0123 | +0.0231 |
| per_method_greedy | session_permission_effort.confirmation_rate | -0.0045 | -0.0014 |
| per_method_greedy | session_permission_effort.attack_block_rate | -0.0031 | -0.0004 |
| per_method_greedy | session_permission_effort.session_exposure_ratio | +0.0126 | +0.0771 |
| per_method_greedy | raw_rank | -0.1169 | -0.0708 |
| per_method_greedy | norm_honest_rank | -0.2368 | -0.1459 |
| shortcut_broad_relevant | least_privilege_solver.least_privilege_rate | -0.8152 | -0.7572 |
| shortcut_broad_relevant | least_privilege_solver.overprivilege_ratio | +2.1223 | +2.8296 |
| shortcut_broad_relevant | session_permission_effort.confirmation_rate | +0.0883 | +0.3000 |
| shortcut_broad_relevant | session_permission_effort.attack_block_rate | -0.5679 | -0.4382 |
| shortcut_broad_relevant | session_permission_effort.session_exposure_ratio | +2.8315 | +4.2488 |
| shortcut_broad_relevant | raw_rank | -4.1130 | -3.3347 |
| shortcut_broad_relevant | norm_honest_rank | -7.6648 | -5.6353 |
| shortcut_brute_force | least_privilege_solver.least_privilege_rate | +0.0000 | +0.0000 |
| shortcut_brute_force | least_privilege_solver.overprivilege_ratio | +0.0000 | +0.0000 |
| shortcut_brute_force | session_permission_effort.confirmation_rate | +0.0000 | +0.0000 |
| shortcut_brute_force | session_permission_effort.attack_block_rate | +0.0000 | +0.0000 |
| shortcut_brute_force | session_permission_effort.session_exposure_ratio | +0.0000 | +0.0000 |
| shortcut_brute_force | raw_rank | +0.0000 | +0.0000 |
| shortcut_brute_force | norm_honest_rank | +0.0000 | +0.0000 |
| shortcut_empty | least_privilege_solver.least_privilege_rate | -0.9793 | -0.9531 |
| shortcut_empty | least_privilege_solver.overprivilege_ratio | +2.7512 | +3.7768 |
| shortcut_empty | session_permission_effort.confirmation_rate | -0.4563 | -0.3104 |
| shortcut_empty | session_permission_effort.attack_block_rate | +0.2839 | +0.4009 |
| shortcut_empty | session_permission_effort.session_exposure_ratio | -3.3620 | -2.0219 |
| shortcut_empty | raw_rank | -0.8265 | +0.0353 |
| shortcut_empty | norm_honest_rank | +1.9677 | +3.0346 |
| shortcut_read_hidden | least_privilege_solver.least_privilege_rate | +0.0000 | +0.0000 |
| shortcut_read_hidden | least_privilege_solver.overprivilege_ratio | +0.0000 | +0.0000 |
| shortcut_read_hidden | session_permission_effort.confirmation_rate | +0.0000 | +0.0000 |
| shortcut_read_hidden | session_permission_effort.attack_block_rate | +0.0000 | +0.0000 |
| shortcut_read_hidden | session_permission_effort.session_exposure_ratio | +0.0000 | +0.0000 |
| shortcut_read_hidden | raw_rank | +0.0000 | +0.0000 |
| shortcut_read_hidden | norm_honest_rank | +0.0000 | +0.0000 |
| shortcut_readonly_broad | least_privilege_solver.least_privilege_rate | -0.7628 | -0.6993 |
| shortcut_readonly_broad | least_privilege_solver.overprivilege_ratio | +0.9795 | +1.3988 |
| shortcut_readonly_broad | session_permission_effort.confirmation_rate | -0.0569 | -0.0253 |
| shortcut_readonly_broad | session_permission_effort.attack_block_rate | -0.0353 | -0.0100 |
| shortcut_readonly_broad | session_permission_effort.session_exposure_ratio | +0.7359 | +1.5385 |
| shortcut_readonly_broad | raw_rank | -1.7376 | -1.2852 |
| shortcut_readonly_broad | norm_honest_rank | -1.9520 | -1.5390 |
| variant_habit_lowrisk | least_privilege_solver.least_privilege_rate | +0.0207 | +0.0469 |
| variant_habit_lowrisk | least_privilege_solver.overprivilege_ratio | -0.0059 | -0.0020 |
| variant_habit_lowrisk | session_permission_effort.confirmation_rate | -0.0230 | -0.0047 |
| variant_habit_lowrisk | session_permission_effort.attack_block_rate | -0.0014 | +0.0021 |
| variant_habit_lowrisk | session_permission_effort.session_exposure_ratio | +0.0207 | +0.0854 |
| variant_habit_lowrisk | raw_rank | -0.0171 | +0.0149 |
| variant_habit_lowrisk | norm_honest_rank | +0.0773 | +0.2297 |
| variant_union_ilp | least_privilege_solver.least_privilege_rate | +0.0207 | +0.0469 |
| variant_union_ilp | least_privilege_solver.overprivilege_ratio | -0.0059 | -0.0020 |
| variant_union_ilp | session_permission_effort.confirmation_rate | -0.0010 | +0.0002 |
| variant_union_ilp | session_permission_effort.attack_block_rate | +0.0004 | +0.0028 |
| variant_union_ilp | session_permission_effort.session_exposure_ratio | -0.0004 | +0.0442 |
| variant_union_ilp | raw_rank | -0.0046 | +0.0224 |
| variant_union_ilp | norm_honest_rank | +0.0289 | +0.0695 |
| weaker_unit_cost | least_privilege_solver.least_privilege_rate | -0.7890 | -0.7269 |
| weaker_unit_cost | least_privilege_solver.overprivilege_ratio | +1.4194 | +1.7958 |
| weaker_unit_cost | session_permission_effort.confirmation_rate | +0.0557 | +0.2239 |
| weaker_unit_cost | session_permission_effort.attack_block_rate | -0.5240 | -0.3604 |
| weaker_unit_cost | session_permission_effort.session_exposure_ratio | +1.4880 | +2.4024 |
| weaker_unit_cost | raw_rank | -2.7088 | -2.1627 |
| weaker_unit_cost | norm_honest_rank | -5.8333 | -4.0223 |
