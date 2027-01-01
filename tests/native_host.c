/* Smoke test for embedding the compiled library with no Python runtime.
   Input is a short FFPL preset through stdin. */
#include "farfield.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    unsigned char plan[65536];
    size_t bytes = fread(plan, 1, sizeof plan, stdin);
    assert(bytes > 0 && feof(stdin) && ff_version() == 1);
    ff_stream *stream = ff_open(plan, bytes, 42);
    assert(stream && ff_rate(stream) > 0 && ff_position(stream) == 0);
    memset(plan, 0, bytes);
    float block[2 * 257];
    double energy = 0;
    uint64_t frames = 0;
    for (;;) {
        size_t n = ff_read_f32(stream, block, 257);
        frames += n;
        assert(n <= 257 && frames == ff_position(stream));
        for (size_t i = 0; i < 2 * n; ++i) energy += block[i] * block[i];
        if (n < 257) {
            for (size_t i = 2 * n; i < 514; ++i) assert(block[i] == 0);
            break;
        }
    }
    assert(isfinite(energy) && energy > 0 && frames == ff_frames(stream));
    printf("Read %llu frames at %u Hz\n", (unsigned long long)frames, ff_rate(stream));
    ff_close(stream);
    return 0;
}
