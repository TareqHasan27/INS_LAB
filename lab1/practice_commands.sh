#!/bin/bash
# Lab 1 practice commands (safe to run). Run this in the Linux home (~), NOT inside /mnt/e (NTFS ignores chmod).
# Usage:  bash practice_commands.sh | tee practice_output.txt

echo "=== Ex 6/7: permissions ==="
mkdir -p ~/lab1_test && cd ~/lab1_test
touch foobar
ls -l foobar
chmod u=rw,g=r,o=r foobar && ls -l foobar
chmod g-w foobar && ls -l foobar
chmod ug+x foobar && ls -l foobar
chmod 764 foobar && ls -l foobar

echo "=== Ex 7-4: directory tree ==="
mkdir -p dir/sub && touch dir/sub/f.txt
chmod -R u+rw,g+rw,o-rwx dir
ls -lR dir

echo "=== Ex 11: environment variables ==="
env | grep PATH
echo $HOME
PATH=/data/kurs/adit/bin:/data/kurs/TDDI09/bin:$PATH
export PATH
echo $PATH

echo "=== Ex 12: redirection ==="
stdio() { echo OOOO; echo EEEE >&2; }
echo "--- (a) command > file1"
stdio > file1;            echo "[file1]:"; cat file1
echo "--- (b) command 2>&1 > file1"
stdio 2>&1 > file1;       echo "[file1]:"; cat file1
echo "--- (c) command > file1 2>&1"
stdio > file1 2>&1;       echo "[file1]:"; cat file1

echo "=== Ex 13: pipelines ==="
ls ~ | grep -i doc
ls -laR ~ > /tmp/HOMEFILES
find / -type f -perm -o+w 2>/dev/null | head -20
echo "--- 13-1(b) and (c)"
stdio 2>&1 | grep -i E
stdio 2>&1 >/dev/null | grep -i E

echo "=== Ex 14-2/14-4: background process ==="
ping 127.0.0.1 > /dev/null &
sleep 1
ps aux | grep "[p]ing 127.0.0.1"
kill $!
ping 127.0.0.1 > /dev/null &
sleep 1
pkill ping
echo "done"
