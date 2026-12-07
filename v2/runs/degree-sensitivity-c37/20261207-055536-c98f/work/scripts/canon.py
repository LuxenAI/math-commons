import sys
def canon(fn):
    rep={}; out=set()
    lines=[l.split() for l in open(fn)]
    for t in lines:
        if t[0]=='L': rep[t[1]]=t[3]; out.add(('L',t[2],t[3],t[4]))
    for t in lines:
        if t[0]=='H':
            terms=t[5:]; out.add(('H',t[1],t[2],t[3],tuple(sorted((rep[terms[i]],terms[i+1]) for i in range(0,len(terms),2)))))
    return out
print(canon(sys.argv[1])==canon(sys.argv[2]))
