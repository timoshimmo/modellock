/* Disposable guest launcher. No host-side use. */
#include <unistd.h>
#include <sys/prctl.h>
#include <sys/resource.h>
#include <grp.h>
#include <stdlib.h>
#include <string.h>
static void cap(int key, rlim_t n) {
    struct rlimit r = {n,n};
    if (setrlimit(key,&r)) _exit(91);
}
int main(int argc, char **argv) {
    if(argc!=2 || getpid()==1 || getuid()!=0) return 90;
    int uid = atoi(argv[1]);
    if(uid!=2001 && uid!=2002) return 90;
    cap(RLIMIT_CORE,0);
    cap(RLIMIT_AS,6UL<<30);
    cap(RLIMIT_FSIZE,1<<20);
    cap(RLIMIT_CPU,180);
    cap(RLIMIT_NPROC,64);
    cap(RLIMIT_NOFILE,256);
    if(setgroups(0,NULL)||setgid(uid)||setuid(uid)||prctl(PR_SET_NO_NEW_PRIVS,1,0,0,0)) return 92;
    clearenv();
    setenv("PATH","/bin:/usr/bin",1);
    setenv("HOME","/tmp",1);
    setenv("TMPDIR","/tmp",1);
    setenv("LC_ALL","C",1);
    setenv("OPENBLAS_NUM_THREADS","1",1);
    setenv("OMP_NUM_THREADS","1",1);
    if(uid==2001) {
        setenv("PYTHONPATH","/opt/wheels",1);
        execl("/opt/py/bin/python","/opt/py/bin/python","-BS","/entry.py",NULL);
    } else {
        execl("/usr/bin/blender","/usr/bin/blender","-b","--factory-startup","--disable-autoexec","-t","1","--python-exit-code","1","-P","/entry.py",NULL);
    }
    return 93;
}
