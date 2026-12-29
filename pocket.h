#pragma once
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef struct pl_db pl_db;
const char* pl_backend(void);
pl_db* pl_open(const char* path);
void pl_close(pl_db* db);
/* UTF-8 output. Returns required bytes including NUL, or zero on error.
   If capacity is too small no bytes are written. */
size_t pl_ask(const pl_db* db,const char* question,char* output,size_t capacity);
size_t pl_sat(const char* constraints,char* output,size_t capacity);
#ifdef __cplusplus
}
#endif
