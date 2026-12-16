set $ip = (void*)tcl_interp()
printf "interp=%p\n", $ip
call (int) Tcl_SetVar2($ip, "env", "MAX_REPAIR_ANTENNAS_ITER_DRT", "2", 0)
detach
quit
