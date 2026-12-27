#include <iostream>
#include <vector>
#include <cstdint>
using namespace std;
int main() {
    int n,m;
    if (!(cin>>n>>m) || n!=4 || m>20 || m<0) return 2;
    vector<vector<int64_t>> c(n,vector<int64_t>(m));
    for(auto &r:c)for(auto &v:r)if(!(cin>>v)||v<=0)return 2;
    uint64_t total=1ULL<<(2*m), good=0;
    for(uint64_t a=0;a<total;++a){
        vector<vector<int>> b(n);
        uint64_t word=a;
        for(int g=0;g<m;++g){ b[word&3].push_back(g);word>>=2; }
        bool ok=true;
        for(int i=0;i<n && ok;++i){
            for(int g:b[i]){
                int64_t own=0;
                for(int h:b[i])if(h!=g)own+=c[i][h];
                for(int j=0;j<n;++j)if(i!=j){
                    int64_t other=0;
                    for(int h:b[j])other+=c[i][h];
                    if(own>other){ok=false;break;}
                }
                if(!ok)break;
            }
        }
        if(ok)++good;
    }
    cout<<"allocations="<<total<<" efx_allocations="<<good<<"\n";
}

