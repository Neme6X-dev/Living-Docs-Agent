#include <stdio.h>

static int internal_helper(int x) {
    return x * 2;
}

int add(int a, int b) {
    int tmp = internal_helper(a);
    return tmp + b;
}
