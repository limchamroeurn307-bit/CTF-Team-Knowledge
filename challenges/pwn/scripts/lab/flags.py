"""Fake lab flags only."""
FLAGS = {
    "01": "FLAG{return_to_win}", "02": "FLAG{neighbours_share_memory}", "03": "FLAG{your_code_on_their_stack}",
    "04": "FLAG{percent_p_reads_the_stack}", "05": "FLAG{leak_then_return_to_libc}", "06": "FLAG{gadgets_all_the_way_down}",
    "07": "FLAG{minus_one_is_very_large}", "08": "FLAG{leak_the_canary_keep_it_alive}",
    "09": "FLAG{freed_but_not_forgotten}", "10": "FLAG{erase_the_key_free_it_twice}", "11": "FLAG{poisoned_tcache_points_anywhere}",
    "12": "FLAG{overflow_into_the_next_chunk}", "13": "FLAG{one_leak_defeats_pie}", "14": "FLAG{two_bytes_and_some_luck}",
    "15": "FLAG{exit_now_means_win}", "16": "FLAG{leave_ret_moves_the_stack}", "17": "FLAG{less_than_or_equal_is_one_too_many}",
    "18": "FLAG{open_read_write_no_shell_needed}", "19": "FLAG{sigreturn_sets_every_register}", "20": "FLAG{the_linker_resolves_system_for_us}",
    "21": "FLAG{checked_then_swapped}",
}
