set $ip = (void*)tcl_interp()
printf "ip=%p\n", $ip
call (int)Tcl_SetVar2($ip, "env", "MAX_REPAIR_ANTENNAS_ITER_DRT", "2", 0)
set $v = (char*)Tcl_GetVar2($ip, "env", "MAX_REPAIR_ANTENNAS_ITER_DRT", 0)
printf "v=%p\n", $v
if $v != 0
  printf "val=%s\n", $v
end
detach
