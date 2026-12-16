set $ip = (void*)tcl_interp()
p (int) Tcl_SetVar2($ip, "env", "MAX_REPAIR_ANTENNAS_ITER_DRT", "2", 0)
p (char*) Tcl_GetVar2($ip, "env", "MAX_REPAIR_ANTENNAS_ITER_DRT", 0)
detach
