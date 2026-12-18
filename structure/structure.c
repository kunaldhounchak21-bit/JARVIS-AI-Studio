#include<stdio.h>
#include<string.h>
typedef char p;
int main(){
    struct book{
        int pages;
        float rating;
        p grade;
        p name[50];

    }boom,doom,avange;
    boom.pages=200;
    boom.rating=8.0;
    boom.grade='A';
    strcpy(boom.name, "DRdoom");
    printf("%d\n",boom.pages);
    printf("%s\n", boom.name);
    printf("\nSo now will diclare my cutu bbu as an structure\n ");
    struct ananya{
        float height;
        float age ;
        p grade;
        p name[22];
        p mood[60];
    }a1nanya;
    strcpy(a1nanya.name,"Ananaya");
    a1nanya.height=5.3;
    a1nanya.age=18;
    a1nanya.grade='A';
    strcpy(a1nanya.mood,"Well it deponds upon you so you better be good");
    printf("%s\n",a1nanya.name);
    printf("%s\n",a1nanya.mood);
    printf("\n");

    return 0;
}