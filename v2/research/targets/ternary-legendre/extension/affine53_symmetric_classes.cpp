// Isolate the reflection-symmetric 17-sets inside the unrestricted mask scan.
// Compile as a separate translation unit. No file or checkpoint is modified.
#define main affine53_binary_cli_main
#include "affine53_binary.cpp"
#undef main

int main(){
    try {
        std::array<int,26> powers{};
        for(int i=0,x=1;i<26;i++,x=2*x%53) powers[i]=x;
        const Row lim=Row{1}<<26, mask=lim-1;
        Stats st{}; Word total=0,n2=0,n4=0;
        // The bit pattern of eight occupied opposite pairs determines E.
        for(Row v=(Row{1}<<8)-1;v<lim;){
            ++total;Row rotated=v;bool keep=true;int ties=0;
            for(int i=0;i<26;i++){
                if(rotated>v){keep=false;break;}
                ties+=rotated==v;
                rotated=((rotated<<1)&mask)|(rotated>>25);
            }
            if(keep){
                check(ties==1||ties==2,"unexpected stabilizer");
                n2+=ties==1;n4+=ties==2;
                Word e=1;
                for(int i=0;i<26;i++)if((v>>i)&1)
                    e|=(Word{1}<<powers[i])|(Word{1}<<(53-powers[i]));
                filter(e,st);
            }
            Row bit=v&(~v+1),top=v+bit;
            v=top|(((top^v)>>2)/bit);
        }
        check(total==1562275 && n2==60060 && n4==55 && st.inputs==60115,"symmetric orbit count");
        check(st.weight==st.real,"a symmetric first class lost reality");
        std::cout<<"centered_sets "<<total<<" orbits "<<st.inputs<<" order2 "<<n2<<" order4 "<<n4
                 <<" consistent "<<st.consistent<<" linear "<<st.linear<<" odd "<<st.odd
                 <<" balanced "<<st.weight<<" real "<<st.real<<" affine "<<st.affine<<'\n';
        return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
