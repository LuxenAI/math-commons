# Ad-hoc mutation test: C7 must fail if the Bernstein data or the column convention is wrong.
import importlib.util, random
spec=importlib.util.spec_from_file_location('v',os.path.join(os.path.dirname(os.path.abspath(__file__)),'verify.py'))
v=importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
rng=random.Random(5)
k=v.Kernel(3,4)
leaves=[((1,0,0),(1,0,0),(2,0,0)), ((0,1,1),(1,0,0),(1,0,0)), ((2,0,0),(3,0,0),(4,0,0))]
print('genuine:', v.check_C7(k, leaves, 'genuine', rng, 10**6))
# mutation 1: swap the M_a and M_{a+1} rows in one interval's vectors
k2=v.Kernel(3,4); sc,V=k2.integer((1,0,0)); k2.intv[(1,0,0)]=(sc,[(x[1],x[0],x[2]) for x in V])
print('rows swapped (expect FAIL):', v.check_C7(k2, leaves[:2], 'mut1', rng, 10**6))
# mutation 2: use degree D-1 Bernstein data shifted (wrong polynomial)
k3=v.Kernel(3,4); sc,V=k3.integer((2,0,0)); k3.intv[(2,0,0)]=(sc,V[1:]+V[:1])
print('index shift (expect FAIL):', v.check_C7(k3, leaves[2:], 'mut2', rng, 10**6))
