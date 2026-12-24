F="-O3 -march=native -ffast-math -mprefer-vector-width=512 -fopenmp-simd"
gcc $F -o rz rz.c -lm && gcc $F -DW=1080 -DH=1920 -o rzv rz.c -lm
