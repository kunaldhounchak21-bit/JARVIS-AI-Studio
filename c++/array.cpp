#include<iostream>
#include<string>
#include<ctime>
typedef std::string string;
auto& print=std::cout;
int main(){
   string array[]={"Kunal","Books","Dipender"};
   print << array[0]<<'\n';
   sizeof(array);
   print<<sizeof(array)/sizeof(string)<<'\n';
   srand(time(0));
   int random=rand()%3;
   switch(random){
    case 0:
        print<<array[random];
        break;
    
     case 1:
        print<<array[random]<<'\n';
        break;
    
     case 2:
        print<<array[random];
        break;
    
   }







    return 0;
}