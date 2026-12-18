#include<iostream>
#include<vector>
//typedef std::string string;
using string=std::string;//typedef and this function the same
auto& print=std::cout;
int main(){
    string name="kunal Dhounchak";
    print<<name<<'\n';
    print<<"MY name is "<<name;
    int age=4422;
    long long boom=132323123;
    double see=31.313;
    print<<'\n'<<age<<boom<<name<<" this is  what i learned in c++ basic";

    // we are gonna be doing the basic calculations
    age+=323323;// this will + 323323 in 4422 in c ++
    print<<'\n'<<age;
    // too bbe honest everything is the samw as we did in c language nothing is too different from it
    // now we will do some conversion
    int c='d';
    print<<'\n'<<c;
    char cs=100;
    print<<'\n'<<cs;
    int p=334.34;
    std::cout<<'\n'<<p;







    return 0;
}

