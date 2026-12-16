p (int) getpid()
p (char*) strdup("hello")
set $ip = (void*) tcl_interp()
p $ip
p (char*) Tcl_SetVar2($ip, "env", "MAX_REPAIR_ANTENNAS_ITER_DRT", "2", 0)
p (char*) Tcl_GetVar2($ip, "env", "MAX_REPAIR_ANTENNAS_ITER_DRT", 0)
detach
