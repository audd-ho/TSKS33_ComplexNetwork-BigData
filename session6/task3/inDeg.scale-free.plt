#
# scale-free. G(10000, 21674). 1713 (0.1713) nodes with in-deg > avg deg (4.3), 797 (0.0797) with >2*avg.deg (Wed Dec 18 22:28:00 2024)
#

set title "scale-free. G(10000, 21674). 1713 (0.1713) nodes with in-deg > avg deg (4.3), 797 (0.0797) with >2*avg.deg"
set key bottom right
set logscale xy 10
set format x "10^{%L}"
set mxtics 10
set format y "10^{%L}"
set mytics 10
set grid
set xlabel "In-degree"
set ylabel "Count"
set tics scale 2
set terminal png font arial 10 size 1000,800
set output 'inDeg.scale-free.png'
plot 	"inDeg.scale-free.tab" using 1:2 title "" with linespoints pt 6
