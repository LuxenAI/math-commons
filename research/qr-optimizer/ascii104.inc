// Full forward 104, no Byte excess. See ASCII104.md.
// The profile grouping keeps Y, headers, cells and words fixed here.
    static bool byteASCII104(const Pattern& v) {
        return v.full==1 && v.headers==104 && !v.t &&
               0<=v.ascii && v.ascii<=2 &&
               QR_FULL76==104+13*v.cells+8*(v.words+v.ascii);
    }

    bool costly104(int d,int k) const {
        if (reverse || !precise || !byteASCII104(lim) ||
                (initialPage!=29 && initialPage!=30)) return false;
        // Even a guessed solution could keep every segment at narrow
        // widths. A declared solution is necessary in the tested cases.
        int n=2*lim.cells+lim.words+lim.ascii;
        if (8*n+12*(lim.cells+lim.words+lim.ascii)+lim.cells>=QR_NARROW)
            return false;
        // The first high base word needs an explicit assignment. All
        // omitted native cells are initial H or S identities, never K.
        int runs=lim.cells+lim.words-lim.u;
        int eligible=lim.cells-d;
        return 8*n+32*runs-5*eligible-4*k>QR_MIDDLE;
    }
