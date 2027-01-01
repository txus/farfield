#ifndef FARFIELD_H
#define FARFIELD_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef struct ff_stream ff_stream;
uint32_t ff_version(void);
/* Copies a trusted FFPL session from farfield.native.compile_plan.
   NULL on invalid layout, unsupported version or allocation failure.
   Serialize access to each stream and call ff_close exactly once. */
ff_stream *ff_open(const uint8_t *plan, size_t bytes, uint64_t seed);
void ff_close(ff_stream *);
uint32_t ff_rate(const ff_stream *);
uint64_t ff_position(const ff_stream *);
uint64_t ff_frames(const ff_stream *);
/* Output capacity must be 2 * frames samples. Interleaved raw stereo at ff_rate,
   no normalization or clipping. Both return frames produced, zero-fill the
   remainder at EOF, and advance the same clock. Call on a synthesis worker. */
size_t ff_read(ff_stream *, double *output, size_t frames);
size_t ff_read_f32(ff_stream *, float *output, size_t frames);
/* Offline only. Normalize the complete stereo mix in place to a linear
   peak in [0,1], then apply the two edge fades. False on invalid input. */
bool ff_master(double *output, size_t frames, double target, size_t fade_frames);
#ifdef __cplusplus
}
#endif
#endif
