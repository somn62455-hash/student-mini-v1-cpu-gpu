#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "student_mini_scalar.h"

/* Output record: 4 x u32 header, 32 x u16 output bits, 8 x u8 selected. */
typedef struct {
    uint32_t status, count, selected_count, primitive;
    uint16_t output[32];
    uint8_t selected[8];
} host_result;

int main(int argc, char **argv) {
    if (argc != 4) {
        fprintf(stderr, "usage: %s inputs.bin count out.bin [reps]\n", argv[0]);
        return 2;
    }
    const char *inpath = argv[1];
    long count = strtol(argv[2], 0, 0);
    const char *outpath = argv[3];
    long reps = argc > 4 ? strtol(argv[4], 0, 0) : 1;
    FILE *fi = fopen(inpath, "rb");
    if (!fi) { perror("inputs"); return 1; }
    uint8_t *input = malloc((size_t)count * STUDENT_MINI_RECORD_BYTES);
    if (!input || fread(input, STUDENT_MINI_RECORD_BYTES, (size_t)count, fi) != (size_t)count) {
        fprintf(stderr, "short input\n"); return 1;
    }
    fclose(fi);
    FILE *fo = fopen(outpath, "wb");
    if (!fo) { perror("out"); return 1; }
    for (long r = 0; r < reps; ++r) {
        for (long i = 0; i < count; ++i) {
            student_mini_result res;
            memset(&res, 0, sizeof(res));
            student_mini_execute(input + (size_t)i * STUDENT_MINI_RECORD_BYTES, &res);
            host_result hr;
            memset(&hr, 0, sizeof(hr));
            hr.status = res.status;
            hr.count = res.count;
            hr.selected_count = res.selected_count;
            hr.primitive = (uint32_t)res.primitive;
            memcpy(hr.output, res.output, sizeof(hr.output));
            memcpy(hr.selected, res.selected, sizeof(hr.selected));
            if (fwrite(&hr, sizeof(hr), 1, fo) != 1) { perror("write"); return 1; }
        }
    }
    fclose(fo);
    free(input);
    return 0;
}
