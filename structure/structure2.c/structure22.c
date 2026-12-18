#include<stdio.h>
#include<stdbool.h>
#include<string.h>
typedef struct book{
    int pages;
    int self;
    char name[50];
}book;
int main(){
    book a;
    a.pages=300;
    a.self=12;
    strcpy(a.name,"Yayahhis");
    book b;
    b.pages=4000;
    b.self=332;
    strcpy(b.name,"theee");
    book c;
    c=a;//so this is an deep copy only in structure we can havee this
    printf("%d",c.pages);
    printf("\n%s",c.name);

}
