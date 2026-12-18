#include <stdio.h>

int main()
{
    FILE *ptr;
    ptr = fopen("example.txt", "w");
    char str[128] = "Hello World!";
    int roll=200;
    char grade='A';
    fprintf(ptr, "%s", str);
    fprintf(ptr,"\n%d",roll);
    fprintf(ptr,"\n%d",grade);
}