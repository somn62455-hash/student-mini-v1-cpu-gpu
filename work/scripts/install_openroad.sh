#!/usr/bin/env bash
set -e
mkdir -p /home/nay/cpup3/tools/orfs/tools/install/OpenROAD/bin /home/soclab/.local/bin /home/soclab/tools/oss-cad-suite/bin
cp /home/nay/cpup3/tools/orfs/tools/OpenROAD/build/bin/openroad /home/nay/cpup3/tools/orfs/tools/install/OpenROAD/bin/openroad
cat > /home/soclab/.local/bin/openroad <<'EOF'
#!/bin/sh
export LD_LIBRARY_PATH=/home/nay/cpup3/tools/ortools/lib:/home/nay/cpup3/tools/orfs/tools/install/OpenROAD/bin:$LD_LIBRARY_PATH
exec /home/nay/cpup3/tools/orfs/tools/install/OpenROAD/bin/openroad "$@"
EOF
chmod +x /home/soclab/.local/bin/openroad
ln -sf /usr/bin/yosys /home/soclab/tools/oss-cad-suite/bin/yosys
/home/soclab/.local/bin/openroad -version
/home/soclab/tools/oss-cad-suite/bin/yosys -V
