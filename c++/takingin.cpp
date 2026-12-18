//in this we will take some input
#include<iostream>
#include<string>
typedef std::string string;
auto& print= std::cout;
auto& input= std::cin;
int main(){
    std::cout<<"Bro what is your age ";
    int age;
    //input >>age;
    std::cin >>age;//in this i can write my name but after spaces it wiill stop
    print<<"hellow brotherrr your age is "<<age<<'\n';
    std::string name;
    std::getline(std::cin>>std::ws,name);//here i used std::ws to clear the new line character and load thsi coded
    std::cout<<'\n'<<name;
    





    return 0;
}