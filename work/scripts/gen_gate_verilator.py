import re, sys
from pathlib import Path
ROOT=Path('/home/nay/cpup3/opt/sources')
sys.path.insert(0,str(ROOT))
from scripts.student_mini_gatesim import liberty_cells, parse_expr

lib=Path('/home/nay/cpup3/tools/orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib')
cells=liberty_cells(lib)
netlist=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/topflat8/1_2_yosys.v')
trace=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/home/nay/cpup3/work_gate/short-trace.txt')
work=Path(sys.argv[3]) if len(sys.argv)>3 else Path('/home/nay/cpup3/work_gate/vsim')
work.mkdir(parents=True, exist_ok=True)

def emit(tree):
    op=tree[0]
    if op=='const': return "1'b%d"%tree[1]
    if op=='var': return tree[1]
    if op=='not': return "(~%s)"%emit(tree[1])
    if op=='and': return "(%s & %s)"%(emit(tree[1]),emit(tree[2]))
    if op=='or': return "(%s | %s)"%(emit(tree[1]),emit(tree[2]))
    if op=='xor': return "(%s ^ %s)"%(emit(tree[1]),emit(tree[2]))
    raise ValueError(op)

t=netlist.read_text()
used=sorted(set(re.findall(r'^\s+(sky130_fd_sc_hd__\w+)\s', t, re.M)))
print('used cell types',len(used))
out=[]
for name in used:
    c=cells[name]
    if c['tristate']:
        print('WARN tristate',name)
    if c['ff']:
        ff=c['ff']
        clk=ff['clocked_on'].strip()
        pol=not clk.startswith('!')
        clkpin=clk.lstrip('!').strip('() ')
        # async reset/preset active condition
        ins=[p for p in c['inputs']]
        outs=list(c['outputs'].keys())
        if len(c['outputs'])!=1 or 'Q' not in c['outputs']:
            # could have Q and Q_N? check
            print('stateful outputs',name,c['outputs'])
        ports=[]
        for p in ins: ports.append('input wire '+p)
        for p in outs: ports.append('output wire '+p)
        # output Q comes from IQ; check function
        q_expr=c['outputs'][outs[0]]
        body=[]
        body.append('  reg IQ;')
        if q_expr=='IQ': body.append('  assign %s = IQ;'%outs[0])
        elif q_expr=='!IQ': body.append('  assign %s = ~IQ;'%outs[0])
        else: body.append('  assign %s = %s;'%(outs[0], emit(parse_expr(q_expr))))
        ns=emit(parse_expr(ff['next_state']))
        conds=[]
        sens=['posedge '+clkpin]
        pre_stmts=[]
        if ff['clear']:
            ct=parse_expr(ff['clear'])
            # assume clear active condition (e.g., !RESET_B); find var
            vs=[]
            def collect(tr):
                if tr[0]=='var': vs.append(tr[1])
                elif tr[0]!='const':
                    for ch in tr[1:]: collect(ch)
            collect(ct)
            assert len(vs)==1, (name,ff['clear'],vs)
            cp=vs[0]
            active_low = ff['clear'].strip().startswith('!')
            sens.append(('negedge ' if active_low else 'posedge ')+cp)
            pre_stmts.append('if (%s) IQ <= 1\'b0; else '%('(!%s)'%cp if active_low else cp))
        if ff['preset']:
            pt=parse_expr(ff['preset'])
            vs=[]
            def collect2(tr):
                if tr[0]=='var': vs.append(tr[1])
                elif tr[0]!='const':
                    for ch in tr[1:]: collect2(ch)
            collect2(pt)
            cp=vs[0]
            active_low = ff['preset'].strip().startswith('!')
            sens.append(('negedge ' if active_low else 'posedge ')+cp)
            pre_stmts.append('if (%s) IQ <= 1\'b1; else '%('(!%s)'%cp if active_low else cp))
        body.append('  always @(%s) begin'%(' or '.join(sens)))
        if len(pre_stmts)==0:
            body.append('    IQ <= %s;'%ns)
        elif len(pre_stmts)==1:
            body.append('    '+pre_stmts[0]+'IQ <= %s;'%ns)
        else:
            # nested if priority
            s=''
            depth=0
            for pp in pre_stmts:
                body.append('    '+'  '*depth+pp.rstrip()+' begin')
                depth+=1
            body.append('    '+'  '*depth+'IQ <= %s;'%ns)
            for d in range(depth-1,-1,-1):
                body.append('    '+'  '*d+'end')
        body.append('  end')
        mod='module %s(%s);\n%s\nendmodule\n'%(name, ', '.join(p.split()[-1] for p in ports), '\n'.join(['  '+p+';' for p in ports]+body))
        out.append(mod)
    elif c['latch'] or c['icg']:
        raise SystemExit('unsupported latch/icg '+name)
    else:
        ins=c['inputs']; outs=list(c['outputs'].items())
        ports=['input wire '+p for p in ins]+['output wire '+p for p,fn in outs]
        body=[]
        for p,fn in outs:
            if fn is None: raise SystemExit('no function '+name+'.'+p)
            body.append('  assign %s = %s;'%(p, emit(parse_expr(fn))))
        mod='module %s(%s);\n%s\nendmodule\n'%(name, ', '.join(p.split()[-1] for p in ports), '\n'.join(['  '+p+';' for p in ports]+body))
        out.append(mod)
(work/'cells.v').write_text('\n'.join(out))
print('wrote cells.v', (work/'cells.v').stat().st_size)

# macro model matching gatesim cycle semantics (posedge input capture, negedge write/read, no delays)
macro=r'''module sky130_sram_1rw1r_128x256_8(
    clk0,csb0,web0,wmask0,addr0,din0,dout0,
    clk1,csb1,addr1,dout1);
  parameter NUM_WMASKS = 16 ;
  parameter DATA_WIDTH = 128 ;
  parameter ADDR_WIDTH = 8 ;
  parameter RAM_DEPTH = 1 << ADDR_WIDTH;
  input clk0, csb0, web0;
  input [NUM_WMASKS-1:0] wmask0;
  input [ADDR_WIDTH-1:0] addr0;
  input [DATA_WIDTH-1:0] din0;
  output reg [DATA_WIDTH-1:0] dout0;
  input clk1, csb1;
  input [ADDR_WIDTH-1:0] addr1;
  output reg [DATA_WIDTH-1:0] dout1;
  reg csb0_r, web0_r;
  reg [NUM_WMASKS-1:0] wmask0_r;
  reg [ADDR_WIDTH-1:0] addr0_r;
  reg [DATA_WIDTH-1:0] din0_r;
  reg csb1_r;
  reg [ADDR_WIDTH-1:0] addr1_r;
  reg [DATA_WIDTH-1:0] mem [0:RAM_DEPTH-1];
  integer i;
  initial begin
    dout0 = 0; dout1 = 0; csb0_r=1; web0_r=1; csb1_r=1;
    for (i=0;i<RAM_DEPTH;i=i+1) mem[i]=0;
  end
  always @(posedge clk0) begin
    csb0_r <= csb0; web0_r <= web0; wmask0_r <= wmask0; addr0_r <= addr0; din0_r <= din0;
  end
  always @(posedge clk1) begin
    csb1_r <= csb1; addr1_r <= addr1;
  end
  always @(negedge clk0) begin : W
    integer k;
    if (!csb0_r && !web0_r) begin
      for (k=0;k<NUM_WMASKS;k=k+1) if (wmask0_r[k]) mem[addr0_r][k*8 +: 8] <= din0_r[k*8 +: 8];
    end
  end
  always @(negedge clk1) begin : R
    if (!csb1_r) dout1 <= mem[addr1_r];
  end
endmodule
'''
(work/'macro_gate.v').write_text(macro)
# Build wrapper from trace header port order (32-bit word ports for easy C++ access)
hdr=trace.open().read().splitlines()[:60]
ins=[]; outs=[]; clk=None
for line in hdr:
    if not line.startswith('L '): continue
    parts=line.split()
    if parts[1]=='C':
        clk=parts[2]
    elif parts[1]=='I':
        ins.append((parts[2],int(parts[3])))
    elif parts[1]=='O':
        outs.append((parts[2],int(parts[3])))
WI=sum(w for _,w in ins); WO=sum(w for _,w in outs)
NW=(max(WI,WO)+31)//32
if NW>6: raise SystemExit(f'need more than 6 32-bit words: NW={NW}')
print('inputs',len(ins),WI,'outputs',len(outs),WO,'NW',NW,'clock',clk)
lines=[]
ports=['input wire sys_clk']+[f'input wire [31:0] in_w{i}' for i in range(6)]+[f'output wire [31:0] out_w{i}' for i in range(6)]
lines.append('module gate_tb(%s);'%', '.join(ports))
for n,w in ins+outs:
    lines.append(f'  wire [{w-1}:0] p_{n};')
conns=[f'.sys_clk(sys_clk)']+[f'.{n}(p_{n})' for n,_ in ins+outs]
lines.append('  cpu_student_mini_physical_top_asic dut(%s);'%', '.join(conns))
lines.append('  wire [191:0] in_pad = {in_w5,in_w4,in_w3,in_w2,in_w1,in_w0};')
lines.append(f'  wire [{WI-1}:0] in_bus = in_pad[{WI-1}:0];')
lines.append('  assign {%s} = in_bus;'%', '.join('p_'+n for n,_ in ins))
lines.append('  wire [%d:0] out_bus;'%(WO-1))
lines.append('  assign out_bus = {%s};'%', '.join('p_'+n for n,_ in outs))
lines.append('  wire [191:0] out_pad;')
lines.append('  assign out_pad = out_bus;')
for i in range(6):
    lines.append(f'  assign out_w{i} = out_pad[{i*32+31}:{i*32}];')
lines.append('endmodule')
(work/'gate_tb.sv').write_text('\n'.join(lines)+'\n')
(work/'widths.txt').write_text(f'{WI} {WO}\n')
print('wrapper written')
