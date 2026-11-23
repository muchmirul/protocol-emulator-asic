cd /tmp/b17-uart-deadline-image-vox5w74i/tests/attempt1 && /usr/bin/time -f 'exit=%x wall_s=%e peak_rss_KiB=%M' -o late.time timeout --kill-after=1s 20s prlimit --as=536870912 -- vvp test.vvp +mode=3
