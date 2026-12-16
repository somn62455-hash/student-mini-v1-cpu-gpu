set $ip = (void*)tcl_interp()
printf "ip=%p\n", $ip
set $r = (int) Tcl_SetVar2($ip, "env", "MAX_REPAIR_ANTENNAS_ITER_DRT", "2", 0)
printf "r=%d\n", $r
set $v = (char*) Tcl_GetVar2($ip, "env", "MAX_REPAIR_ANTENNAS_ITER_DRT", 0)
printf "v=%p\n", $v
x/s $v
detach
