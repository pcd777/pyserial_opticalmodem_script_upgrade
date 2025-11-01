#include <stdlib.h>

int main() {
    // 直接调用系统命令
    system("python -u com_main.py 1");
    return 0;
}

/*

windres app.rc -O coff -o app.res
gcc run.c app.res -o run.exe

*/