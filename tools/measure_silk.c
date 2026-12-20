/* Single-thread host measurement including the frame loop and enlargement.
   Link with the freestanding engine objects compiled at -O3. */
#include "silk.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static uint8_t pixels[1920*1080*4], reduced[sizeof pixels];
static int compare_cost(const void *a, const void *b) {
    return *(const int *)a-*(const int *)b;
}

int main(void) {
    saver s={0};
    im_saver_config cfg={.width=1920,.height=1080,.year=2026,.month=1,.day=1,.saver=IM_SAVER_SILK};
    void *state=malloc(silk_ops.bytes);
    if (!saver_init(&s,silk_ops,state,silk_ops.bytes,cfg,60)) return 1;
    canvas full={pixels,sizeof pixels,1920,1080}, scratch={reduced,sizeof reduced,1920,1080};
    int costs[61];
    for (unsigned i=0; i<90; ++i) {
        clock_t start=clock();
        frame_result frame=saver_frame(&s,cfg,(i*1000000ULL+59)/60,full,scratch);
        if (frame!=FRAME_PAINTED) return 2;
        int us=(int)((clock()-start)*1000000LL/CLOCKS_PER_SEC);
        unsigned level=s.level;
        saver_cost(&s,us);
        if (s.level!=level) printf("frame %u, %d us, level %u to %u\n",i,us,level,s.level);
        if (i>=29) costs[i-29]=us;
    }
    qsort(costs,61,sizeof *costs,compare_cost);
    printf("1080p median %d us, p95 %d us, final level %u\n",costs[30],costs[57],s.level);
    saver_end(&s);
    free(state);
    return costs[30]>=12000;
}
