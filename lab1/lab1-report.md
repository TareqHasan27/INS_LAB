# CSE-478: Introduction to Computer Security Lab
## Lab 1: Basic Linux Familiarity — Report

**Name:** Mehedi Hasan Tareq  
**ID:** 2021831027  
**Environment:** Ubuntu Linux on WSL2 (bash 5.2.21)

> Full raw outputs are in `practice_output.txt` and `scripts_output.txt` in this folder.  
> Note: WSL mounts Windows drives under `/mnt`, and `chmod` has no effect on them, so all permission experiments were done inside the Linux home directory (`~`).

---

## Exercise 5: Absolute and relative path names

**5-1** In the figure, `ssh` is at `/usr/bin/ssh`.

- (a) CWD = `/usr/bin` → `ssh` (or `./ssh`)
- (b) CWD = `/usr/local/bin` → `../../bin/ssh`

**Reason:** `..` means the parent directory. From `/usr/local/bin`, going up two levels reaches `/usr`, then `bin/ssh`.

---

## Exercise 6: Long format chmod

**6-1**

- (a) `chmod u=rw,g=r,o=r file` (or `chmod u=rw,go=r file`)
- (b) `chmod g-w file`
- (c) `chmod ug+x file`

**Reason:** `=` sets the permissions of a class exactly, while `+` / `-` only add or remove specific bits and leave everything else unchanged.

**Output:**
```
$ ls -l foobar                          -rw-r--r-- 1 tareq tareq 0 Dec  8 15:33 foobar
$ chmod u=rw,g=r,o=r foobar             -rw-r--r-- 1 tareq tareq 0 Dec  8 15:33 foobar
$ chmod g-w foobar                      -rw-r--r-- 1 tareq tareq 0 Dec  8 15:33 foobar
$ chmod ug+x foobar                     -rwxr-xr-- 1 tareq tareq 0 Dec  8 15:33 foobar
$ chmod 764 foobar                      -rwxrw-r-- 1 tareq tareq 0 Dec  8 15:33 foobar
```
Note: `chmod g-w` showed no visible change because the group already had no write permission (default umask 022 removes it).

---

## Exercise 7: Numeric file modes

**7-1**

| Mode | Symbolic | Meaning |
|------|----------|---------|
| (a) 666 | rw-rw-rw- | Everyone can read and write |
| (b) 770 | rwxrwx--- | Owner and group have full access, others none |
| (c) 640 | rw-r----- | Owner read/write, group read, others none |
| (d) 444 | r--r--r-- | Everyone read-only |

(r = 4, w = 2, x = 1)

**7-2** The `-R` (recursive) option, e.g. `chmod -R 755 dir`.

**7-3** On a directory, `x` permission allows traversing it: `cd` into it and access the files inside by name. Without `x`, the contents cannot be accessed even if `r` is set.

**7-4** Answer: **(c)** `chmod -R u+rw,g+rw,o-rwx dir`

- (a) `660`: removes `x` from directories, so nobody can enter them and the files become unreachable.
- (b) `770`: directories work, but every regular file also becomes executable, which was not asked for.
- (c): does not touch the execute bits. Directories keep their `x` (so they can be traversed), regular files stay non-executable, `rw` is granted to user and group, and others lose all access.

**Output (tested with option c):**
```
dir:
drwxrwx--- 2 tareq tareq 4096 Dec  8 15:33 sub

dir/sub:
-rw-rw---- 1 tareq tareq 0 Dec  8 15:33 f.txt
```
The directory kept `x` for user and group, the file has no `x`, and others have no access.

---

## Exercise 8: Owner and group manipulation

**8-1** `chown -R user:group dir`

(Changing the owner requires root privileges, so this was answered from the documentation, not executed.)

---

## Exercise 11: Environment variables

**11-1** Command: `env | grep PATH`

Output (shortened; the full value is in `practice_output.txt`):
```
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/usr/lib/wsl/lib:/mnt/c/WINDOWS/system32: ... (Windows paths appended by WSL) ... :/snap/bin
```
`PATH` is a colon-separated list of directories. When a command is typed without a full path, the shell searches these directories in order to find the executable. (The `/mnt/c/...` entries appear because WSL appends the Windows PATH.)

**11-2** Command: `echo $HOME`

Output:
```
/home/tareq
```
`HOME` holds the path of the current user's home directory.

**11-3** Commands:
```bash
PATH=/data/kurs/adit/bin:/data/kurs/TDDI09/bin:$PATH
export PATH
```
Result of `echo $PATH` (start of the value):
```
/data/kurs/adit/bin:/data/kurs/TDDI09/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin: ...
```
Using `$PATH` on the right-hand side keeps the old value and prepends the new directories, so they are searched first.

---

## Exercise 12: Redirecting output

A stand-in for the lab's `stdio` program was used:
```bash
stdio() { echo OOOO; echo EEEE >&2; }
```

**12-1**

- (a) `command >file1` → stdout goes to `file1`, stderr stays on the terminal.
- (b) `command 2>&1 >file1` → stderr is first pointed to where stdout currently points (the terminal), then stdout is redirected to `file1`. Result: **stdout → file1, stderr → terminal**.
- (c) `command >file1 2>&1` → stdout goes to `file1`, then stderr is made a copy of stdout. Result: **both → file1**.

The order matters because `2>&1` copies where fd 1 points *at that moment*.

**Output:**
```
--- (a) command > file1
EEEE                 <- terminal (stderr)
[file1]:
OOOO
--- (b) command 2>&1 > file1
EEEE                 <- terminal (stderr)
[file1]:
OOOO
--- (c) command > file1 2>&1
[file1]:
OOOO
EEEE
```

---

## Exercise 13: Pipelines

**13-1**

- (a) `ls | grep -i doc` → lists files/directories in the current directory whose names contain "doc" (case-insensitive).
- (b) `command 2>&1 | grep -i fail` → stdout and stderr are both piped to grep; lines containing "fail" are shown.
- (c) `command 2>&1 >/dev/null | grep -i fail` → stderr goes into the pipe, stdout is discarded to `/dev/null`. Only stderr is searched by grep.

**Output (a):** after `touch ~/mydoc.txt ~/Docs_notes.txt`:
```
$ ls ~ | grep -i doc
Docs_notes.txt
mydoc.txt
```
`-i` matched `Docs_notes.txt` even though it starts with a capital D.

**Output (b) vs (c):** counting the lines that reach the pipe shows the difference:
```
$ stdio 2>&1 | wc -l                 2    (stdout + stderr)
$ stdio 2>&1 >/dev/null | wc -l      1    (only stderr)
```

**13-2**

- (a) `ls -laR ~ > /tmp/HOMEFILES` (`-a` includes hidden files, `-R` is recursive)
- (b) `find / -type f -perm -o+w 2>/dev/null`

On WSL the plain `find /` also walks the mounted Windows drives (`/mnt/c/...`), so `-xdev` was added to stay on the Linux filesystem:
```
$ find / -xdev -type f -perm -o+w 2>/dev/null
/init
```

---

## Exercise 14: Processes and jobs

**14-1** Commands: `ping 127.0.0.1`, then `Ctrl+Z`, `jobs`, `fg`, `Ctrl+C`.

```
64 bytes from 127.0.0.1: icmp_seq=100 ttl=64 time=0.058 ms
^Z
[1]+  Stopped                 ping 127.0.0.1
$ jobs
[1]+  Stopped                 ping 127.0.0.1
$ fg
ping 127.0.0.1
64 bytes from 127.0.0.1: icmp_seq=101 ttl=64 time=0.034 ms
...
^C
--- 127.0.0.1 ping statistics ---
105 packets transmitted, 105 received, 0% packet loss, time 192790ms
```
`Ctrl+Z` sends SIGTSTP (suspend), `fg` sends SIGCONT (resume in the foreground), `Ctrl+C` sends SIGINT (terminate). The sequence number continued from 101 because the process was only suspended, not restarted.

**14-2** Commands:
```bash
ping 127.0.0.1 > /dev/null &
ps aux | grep ping
kill <PID>
```
Output of `ps aux`:
```
tareq      17344  0.0  0.0   5088  1316 pts/0    S+   15:33   0:00 ping 127.0.0.1
```

**14-3**
- `kill -9 pid` sends SIGKILL. It cannot be caught or ignored, so the process is terminated immediately without cleanup (last resort).
- `kill -9 -1` sends SIGKILL to every process the user is permitted to signal (PID `-1` means all). As a normal user it kills all of that user's processes (logging them out); as root it would kill nearly everything. (Not executed; answered from `man 2 kill`.)

**14-4** Commands:
```bash
ping 127.0.0.1 > /dev/null &
pkill ping
```
`pkill` terminated the process by name without needing its PID.

---

## Exercise 16: The pager `less`

- 16-1: `g` (or `<`) moves to the beginning of the file
- 16-2: `G` (or `>`) moves to the end of the file
- 16-3: `/option` then Enter starts a search for "option"
- 16-4: `n` moves to the next match (`N` for the previous one)

**16-5** Documentation file: `/usr/share/doc/openssh-client/README.Debian.gz`
(found with `zgrep -n -i x11 /usr/share/doc/openssh-client/README.Debian.gz`; section "X11 Forwarding" starts at line 46)

- (a) The default setting for **ForwardX11 is `no`** (changed because forwarding X11 to untrusted hosts exposes the user to X11 attacks).
- (b) For X11 forwarding to work, **`xauth`** must be installed on the server.

Note: `/usr/share/doc/openssh-server/README.Debian.gz` does not exist because `openssh-server` is not installed on this system.

---

## Shell scripting

Scripts are in the `scripts/` folder. Each was made executable with `chmod +x` and run with `./script.sh`.

```
--- hello.sh
Hello World
--- welcome.sh
Welcome back tareq! Today is Tuesday, which is the best day of the entire week!
Your Bash shell version is: 5.2.21(1)-release. Enjoy!
--- compare.sh
Are UNIX and GNU strings equal?
1
Is 100 equal to 100 ?
0
--- if_example.sh
100 is less than 200!
--- if_else.sh
400 is greater than 200!
--- backup.sh
Files to be included:51
Directories to be included:11
Backup of /home/tareq completed!
Details about the output backup file:
-rw-r--r-- 1 tareq tareq 13012 Dec  8 15:42 /tmp/tareq_home_2026-12-08_154225.tar.gz
```

In `compare.sh`, `echo $?` prints the exit status of the previous command: `0` means true/success and non-zero means false/failure. That is why the failed string comparison prints `1` and the successful numeric comparison prints `0`.

---

## Exercise 17 (optional, no report required)

```bash
sed 's#/bin/tcsh#/bin/sh#g' /etc/passwd > /tmp/passwd_new
```
