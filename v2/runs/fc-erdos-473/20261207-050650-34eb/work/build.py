import json
def isprime(n):
    if n<2: return False
    i=2
    while i*i<=n:
        if n%i==0: return False
        i+=1
    return True
# Stage construction from PROOF.md: start [1]; repeatedly let m = least unused.
# If end e and m have the same parity, first append the least unused x > max(used) with e+x prime.
# Then append fresh x,y (x,y > max used, chosen by search) with e+x, x+y, y+m prime, then m.
seq=[1]; used={1}
M=2000
def least_unused():
    k=1
    while k in used: k+=1
    return k
while True:
    m=least_unused()
    if m>M: break
    e=seq[-1]
    if (e+m)%2==0:
        x=max(used)+1
        while not isprime(e+x): x+=1
        seq.append(x); used.add(x); e=x
    if isprime(e+m):
        seq.append(m); used.add(m); continue
    B=max(used|{m}); found=False
    x=B+1
    while not found:
        if isprime(e+x):
            y=B+1
            while y<B+2000:
                if y!=x and isprime(x+y) and isprime(y+m):
                    found=True; break
                y+=1
        if not found: x+=1
    seq+= [x,y,m]; used|={x,y,m}
assert len(set(seq))==len(seq) and all(isprime(seq[i]+seq[i+1]) for i in range(len(seq)-1))
assert set(range(1,M+1))<=set(seq)
json.dump({"sequence":seq},open("cert/prefix.json","w"))
print(len(seq),max(seq))
