/* Mapper extracted from the generated OpenModelica FMU; see source hashes. */
#include <stdio.h>
#include "fmi2TypesPlatform.h"
fmi2ValueReference mapInputReference2InputNumber(const fmi2ValueReference vr) {
    switch (vr) {
      case 6: return 0; break;
      case 7: return 1; break;
      default:
        return -1;
    }
}
int main(void) {
  printf("%u %u %d %d\n", 0u, mapInputReference2InputNumber(0u), mapInputReference2InputNumber(0u)>=0, mapInputReference2InputNumber(0u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 1u, mapInputReference2InputNumber(1u), mapInputReference2InputNumber(1u)>=0, mapInputReference2InputNumber(1u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 2u, mapInputReference2InputNumber(2u), mapInputReference2InputNumber(2u)>=0, mapInputReference2InputNumber(2u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 4u, mapInputReference2InputNumber(4u), mapInputReference2InputNumber(4u)>=0, mapInputReference2InputNumber(4u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 5u, mapInputReference2InputNumber(5u), mapInputReference2InputNumber(5u)>=0, mapInputReference2InputNumber(5u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 6u, mapInputReference2InputNumber(6u), mapInputReference2InputNumber(6u)>=0, mapInputReference2InputNumber(6u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 7u, mapInputReference2InputNumber(7u), mapInputReference2InputNumber(7u)>=0, mapInputReference2InputNumber(7u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 8u, mapInputReference2InputNumber(8u), mapInputReference2InputNumber(8u)>=0, mapInputReference2InputNumber(8u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 9u, mapInputReference2InputNumber(9u), mapInputReference2InputNumber(9u)>=0, mapInputReference2InputNumber(9u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 10u, mapInputReference2InputNumber(10u), mapInputReference2InputNumber(10u)>=0, mapInputReference2InputNumber(10u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 11u, mapInputReference2InputNumber(11u), mapInputReference2InputNumber(11u)>=0, mapInputReference2InputNumber(11u)!=(fmi2ValueReference)-1);
  printf("%u %u %d %d\n", 12u, mapInputReference2InputNumber(12u), mapInputReference2InputNumber(12u)>=0, mapInputReference2InputNumber(12u)!=(fmi2ValueReference)-1);
  return 0;
}
