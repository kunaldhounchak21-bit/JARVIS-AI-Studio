#include <stdio.h>

int main()
{
    FILE *fp;

    fp = fopen("student.txt", "w");

    if(fp == NULL)
    {
        printf("Unable to open file");
        return 1;
    }

    fprintf(fp, "Roll: %d\n", 101);
    fprintf(fp, "Name: %s\n", "Ravi");
    fprintf(fp, "Marks: %.2f\n", 85.5);

    fclose(fp);

    printf("Data written successfully");

    return 0;
}