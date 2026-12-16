#!/usr/bin/env bash
set -e
cat > /home/soclab/.local/bin/openroad <<'EOF'
#!/bin/sh
export LD_LIBRARY_PATH=/home/nay/cpup3/tools/localdeps/lib:/home/nay/cpup3/tools/ortools/lib:/home/nay/cpup3/tools/orfs/tools/OpenROAD/build_clean/bin:$LD_LIBRARY_PATH
exec /home/nay/cpup3/tools/orfs/tools/OpenROAD/build_clean/bin/openroad "$@"
EOF
chmod +x /home/soclab/.local/bin/openroad
/home/soclab/.local/bin/openroad -version
/home/soclab/.local/bin/openroad -exit /tmp/or_test.tcl | tail -2
