#include<stdio.h>
#include<string.h>
int main (){
    typedef struct c{
        int age;
        char name[30];

    }c;
    c arr[2];
    arr[0].age=18;
    strcpy(arr[0].name,"Ananya");
    
    arr[1].age=19;
    strcpy(arr[1].name,"Kunal");
    for(int i=0;i<2;i++){

    printf("\n%d",arr[i].age);
    printf("\n%s",arr[i].name);
    }
    return 0;
}



