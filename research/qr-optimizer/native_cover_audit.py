"""Small controlled history tests. The pilot graph is deliberately restricted."""
from pathlib import Path
from subprocess import PIPE,run
from tempfile import TemporaryDirectory

from native_cover import CANDIDATE,ROOT,candidate,prices,setup,table,thresholds


def pilot_source():
    # Use the actual expansion, queue storage and join code. Compile a
    # test-only guard so a 7,263-point walk can be checked in seconds.
    # The pilot is neither compiled nor called by native_cover.verify().
    src = (ROOT/'native_carry.cpp').read_text()
    key = '                v.outside=q.outside || !contained(v);'
    assert src.count(key)==1
    return src.replace(key,"""                if(v.n>3)return;
                U id=U(v.p)<<48;
                for(int h=0;h<v.n;++h)id|=U(v.a[h])<<(16*h);
                static const vector<U> allowed=[](){
                    ifstream in("allowed");
                    vector<U> ids;
                    U u;
                    while(in>>u)ids.push_back(u);
                    assert(in.eof() && ids.size()==629 && is_sorted(ids.begin(),ids.end()));
                    return ids;
                }();
                if(!binary_search(allowed.begin(),allowed.end(),id))return;
"""+key)


def verify():
    local = list(table())
    full = candidate()
    best = prices(local,False)
    cutoff = 7264
    removed = [(ord('·')+(ord('←')<<16),'1 suffix 0'),(32<<48,'0 suffix 1')]
    assert all(best[key]==7263 for key,_ in removed)
    assert min(best.values())==7263
    print('Restricted graph pilot with',sum(y<cutoff for y in best.values()),
          'residuals on cheapest shifts')
    bias = ROOT/'native_bias.txt'
    data = setup(local,False,bias)
    right,flags = thresholds(cutoff,639,False)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        src = folder/'pilot.cpp'
        src.write_text(pilot_source())
        (folder/'allowed').write_bytes(CANDIDATE.read_bytes())
        exe = folder/'pilot'
        run(['g++','-std=c++17','-O3',*flags,src,'-o',exe],check=True)
        def launch(graph):
            return run([exe,'639',str(right),bias,'joins',graph],cwd=tmp,
                       input=data,text=True,stdout=PIPE,stderr=PIPE)
        control = launch(CANDIDATE)
        control.check_returncode()
        print(control.stdout,end='')
        assert 'minimum 6449544 threshold 6450432' in control.stdout
        assert 'Cheaper joins covered 2' in control.stdout
        for key,flags in removed:
            reduced = folder/'omitted'
            reduced.write_text(''.join(str(z)+'\n' for z in sorted(full-{key})))
            bad = launch(reduced)
            assert bad.returncode!=0
            expected = 'Uncovered join 6449544 prefix '+flags
            assert expected in bad.stderr,bad.stderr
            print('Omitted',key,'rejected.',expected)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
