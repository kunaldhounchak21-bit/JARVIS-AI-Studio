
#include <stdio.h>

struct Student{
    int roll;
    char name[30];
    float marks;
};

int main()
{
    struct Student s;

    printf("Enter roll, name and marks: ");
    scanf("%d %29s %f", &s.roll, s.name, &s.marks);

    printf("Roll = %d\n", s.roll);
    printf("Name = %s\n", s.name);
    printf("Marks = %.2f\n", s.marks);

    return 0;
}
