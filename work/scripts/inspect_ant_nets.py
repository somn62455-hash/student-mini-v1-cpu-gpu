import os, sys, collections
import odb
from openroad import Design, Tech

odb_path = sys.argv[1] if len(sys.argv) > 1 else '/home/nay/cpup3/tools/orfs/flow/results/sky130hd/cpu_student_mini_physical_top_asic/hierflat_dfi2/5_2_route.odb'
nets_wanted = sys.argv[2:] or ['net27721', 'net42080']
tech = Tech()
design = Design(tech)
design.readDb(odb_path)
block = design.getBlock()

for nn in nets_wanted:
    net = block.findNet(nn)
    print('==== NET', nn, 'found', net is not None)
    if net is None:
        continue
    iterms = list(net.getITerms())
    bterms = list(net.getBTerms())
    print('iterms', len(iterms), 'bterms', len(bterms))
    kinds = collections.Counter()
    for t in iterms:
        inst = t.getInst()
        master = inst.getMaster().getName()
        mterm = t.getMTerm().getName()
        kinds[master] += 1
        if 'diode' in master or len(iterms) <= 12:
            print('  IT', inst.getName(), master, mterm, 'sig', t.getSigType() if hasattr(t,'getSigType') else '')
    print('master counts top', kinds.most_common(10))
    print('diode insts', [(t.getInst().getName(), t.getInst().getMaster().getName()) for t in iterms if 'diode' in t.getInst().getMaster().getName()])
    wire = net.getWire()
    print('wire', wire is not None)
    if wire is None:
        continue
    itr = odb.dbWirePathItr()
    itr.begin(wire)
    path = odb.dbWirePath()
    layer_len = collections.Counter()
    layer_area = collections.Counter()
    layer_shapes = collections.Counter()
    samples = []
    bbox = [10**9, 10**9, -10**9, -10**9]
    while itr.getNextPath(path):
        ps = odb.dbWirePathShape()
        while itr.getNextShape(ps):
            shape = ps.shape
            if shape.isVia():
                via = shape.getTechVia() or shape.getVia()
                names = (via.getBottomLayer().getName(), via.getTopLayer().getName())
                layer_shapes['via:' + via.getName()] += 1
            else:
                lname = shape.getTechLayer().getName()
                x0, y0, x1, y1 = shape.xMin(), shape.yMin(), shape.xMax(), shape.yMax()
                layer_shapes[lname] += 1
                w, h = abs(x1 - x0), abs(y1 - y0)
                layer_len[lname] += max(w, h)
                layer_area[lname] += w * h
                bbox = [min(bbox[0], x0), min(bbox[1], y0), max(bbox[2], x1), max(bbox[3], y1)]
                if lname == 'met5' and len(samples) < 20:
                    samples.append((lname, x0, y0, x1, y1))
    print('wire bbox', bbox)
    print('layer shapes', dict(layer_shapes))
    print('layer approx length (um)', {k: round(v / 1000.0, 1) for k, v in layer_len.items()})
    print('layer shape area (um2)', {k: round(v / 1e6, 1) for k, v in layer_area.items()})
    print('met5 samples', [(l, round(a/1000,1), round(b/1000,1), round(c/1000,1), round(d/1000,1)) for l,a,b,c,d in samples])
