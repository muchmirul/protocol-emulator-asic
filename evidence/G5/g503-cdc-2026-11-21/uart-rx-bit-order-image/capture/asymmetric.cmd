cd /tmp/b17-uart-order-ae_1bhtz/suite/capture && /usr/bin/time -f 'exit=%x wall_s=%e peak_rss_KiB=%M' -o asymmetric.time timeout --kill-after=1s 20s prlimit --as=536870912 -- vvp test.vvp +mode=4
