// Compile reflect.cpp with -DCHECK_MATE_59. One row per retained profile,
// then coverage counters. Standalone from the length-53 norm experiment.
#include <stdexcept>

namespace spectral59 {
using U = __uint128_t;
using L = std::uint64_t;
constexpr int dim = 29, order = 59;
constexpr L moduli[] = {4294966243, 4294966007, 4294964827, 4294962703};

bool prime(L q) {
    if (q < 2) return false;
    for (L d=2; d*d<=q; ++d) if (q%d==0) return false;
    return true;
}

L power(L b, L e, L q) {
    L a=1;
    for (; e; e>>=1) {
        if (e&1) a=a*b%q;
        b=b*b%q;
    }
    return a;
}

struct Transform {
    L table[4][dim][dim]{};
    U bound=1, products[5]={1};
    L inverse[4]{};

    Transform() {
        for (int j=0; j<dim; ++j) bound*=20;
        for (int i=0; i<4; ++i) {
            const L q=moduli[i];
            if (q>UINT32_MAX || !prime(q) || (q-1)%order || products[i]%q==0)
                throw std::logic_error("bad CRT modulus");
            products[i+1]=products[i]*q;
            inverse[i]=power(L(products[i]%q), q-2, q);
            L z=1;
            for (L a=2; z==1; ++a) z=power(a,(q-1)/order,q);
            for (int k=1; k<=dim; ++k)
                for (int j=0, s=1; j<dim; ++j, s=s*2%order) {
                    int t=s*k%order;
                    table[i][k-1][j]=(power(z,t,q)+power(z,order-t,q))%q;
                }
        }
        if (products[4]<=bound) throw std::logic_error("inadequate CRT range");
    }

    U norm(const std::array<int,dim>& d) const {
        U n=0;
        for (int i=0; i<4; ++i) {
            const std::int64_t q=moduli[i];
            L residue=1;
            for (int k=0; k<dim; ++k) {
                std::int64_t v=20;
                for (int j=0; j<dim; ++j) v-=std::int64_t(table[i][k][j])*d[j];
                residue=residue*L((v%q+q)%q)%L(q);
            }
            // Sum before multiplication can reach 2*q, so reduce it first.
            L digit=((residue+L(q)-L(n%L(q)))%L(q))*inverse[i]%L(q);
            n+=products[i]*digit;
        }
        return n;
    }
};

L total=0, outside=0, inert_fail=0, kept=0;
std::vector<L> inert;

void check(const std::array<std::int8_t,dim>& profile) {
    static Transform transform;
    if (inert.empty())
        for (L q=353; q<=50000; q+=354) if (prime(q)) inert.push_back(q);
    std::array<int,dim> d{};
    int sum=0;
    for (int i=0; i<dim; ++i) {
        if (profile[i]%2) throw std::logic_error("odd profile");
        sum+=(d[i]=profile[i]/2);
    }
    if (sum) throw std::logic_error("bad composition");
    ++total;
    U n=transform.norm(d);
    if (!n || n>transform.bound) {
        ++outside;
        return;
    }
    if (n%order!=1) throw std::logic_error("wrong norm residue");
    for (L q: inert) {
        if (n%q) continue;
        U v=n;
        int e=0;
        do {v/=q; ++e;} while (v%q==0);
        if (e%2) {
            ++inert_fail;
            return;
        }
    }
    ++kept;
    std::cout << L(n>>64) << ' ' << L(n);
    for (int x: d) std::cout << ' ' << x;
    std::cout << '\n';
}

void finish() {
    std::cout << "# norms " << total << ' ' << outside << ' ' << inert_fail << ' '
              << inert.size() << ' ' << kept << '\n';
    if (total!=kept+outside+inert_fail || !std::cout) std::abort();
}
}
