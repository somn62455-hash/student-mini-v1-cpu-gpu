set $ip = (void*)tcl_interp()
set $v = (char*)Tcl_GetVar2($ip, "env", "MAX_REPAIR_ANTENNAS_ITER_DRT", 0)
printf "val=%s\n", $v
detach
quit
