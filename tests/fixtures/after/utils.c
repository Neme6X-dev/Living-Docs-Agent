#include <stdio.h>

static int internal_helper(int x) {
    int result = x * 2;
    if (result > 100) {
        return 100;
    }
    return result;
}

int add(int a, int b, int multiplier) {
    int tmp = internal_helper(a);
    return (tmp + b) * multiplier;
}
