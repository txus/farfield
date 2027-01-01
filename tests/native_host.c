/* Smoke test for embedding the compiled library with no Python runtime.
   Input is a short FFPL program or an FFBD bed through stdin. */
#include "farfield.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    unsigned char plan[65536];
    size_t bytes = fread(plan, 1, sizeof plan, stdin);
    assert(bytes > 0 && feof(stdin) && ff_version() == 1);
    bool bed = bytes >= 4 && memcmp(plan, "FFBD", 4) == 0;
    ff_stream *stream = bed ? ff_open_bed(plan, bytes, 42) : ff_open(plan, bytes, 42);
    assert(stream && ff_rate(stream) > 0 && ff_position(stream) == 0);
    memset(plan, 0, bytes);
    float block[2 * 257];
    if (bed) {
        assert(ff_frames(stream) == 0);
        assert(ff_set_hold(stream, ff_rate(stream)));
        assert(ff_read_f32(stream, block, 257) == 257);
        assert(ff_set_hold(stream, 0) && ff_frames(stream) == 0);
        assert(ff_read_f32(stream, block, 257) == 257);
        ff_stop(stream);
        assert(!ff_set_hold(stream, 0));
        assert(ff_frames(stream) == 514 + (ff_rate(stream) * 30 + 500) / 1000);
    } else {
        assert(!ff_set_hold(stream, 0));
    }
    double energy = 0;
    uint64_t frames = ff_position(stream);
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
