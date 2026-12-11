; https://www.chromium.org/chromium-os/developer-library/reference/linux-constants/syscalls/
        SYS_READ equ 0
        SYS_WRITE equ 1
        SYS_OPEN equ 2
        SYS_EXIT equ 60

        O_RDONLY equ 0
        STDOUT equ 1
        STDERR equ 2

        section .rodata
panic_z:
        db "PANIC: ", 0
write_failed_z:
        db "write failed", 0x0a, 0
open_failed_z:
        db "open failed", 0x0a, 0
buf_too_small_z:
        db "buffer is too small", 0x0a, 0
read_failed_z:
        db "read failed", 0x0a, 0

        section .text

panic:                                 ; (const charz *rdi)
        push rdi
        mov rdi, panic_z
        call write_stderr_unchecked

        pop rdi
        call write_stderr_unchecked

        mov rax, SYS_EXIT
        mov rdi, 1
        syscall                        ; no return

exit:                                  ; (int rdi_status)
        mov rax, SYS_EXIT
; rdi already setup
        syscall                        ; no return

strlen:                                ; (const char *rdi) -> rax
        mov rax, rdi
.loop:
        cmp byte [rax], 0
        je .done
        inc rax
        jmp .loop
.done:
        sub rax, rdi
        ret

append_char:                           ; (char *rdi, char al)
        mov dl, al
        call strlen
        add rdi, rax
        mov [rdi], dl
        inc rdi
        mov [rdi], 0
        ret

; clobbers rax, rdi, rsi, rdx
write_stdout_or_die:                   ; (const charz *rdi)
        call strlen
        mov rdx, rax                   ; arg 2: count

        push rax                       ; save count
        mov rax, SYS_WRITE             ; syscall(SYS_WRITE, STDOUT, hello, hello_len)
        mov rsi, rdi                   ; arg 1: buf
        mov rdi, STDOUT                ; arg 0: fd
        syscall                        ; sys_write returns number of bytes written

        pop rsi                        ; pop count, check that all bytes were written
        cmp rax, rsi
        jz .ok

        mov rdi, write_failed_z
        call panic
.ok:
        ret

; clobbers rdi, rsi, rdx, rax
putc:                                  ; (char al)
        mov [rsp - 1], al
        mov rdi, STDOUT
        lea rsi, [rsp - 1]             ; NOTE: not "mov rsi, rsp - 1", which nasm silently turns into "mov rsi, rsp"
        mov rdx, 1
        mov rax, SYS_WRITE
        syscall
        ret

; converts integer to ascii string, null terminates it; buffer must be big enough.
; clobbers: rax, rdi, rdx, rsi, r8
itoa:                                  ; (int rdi, charz* rsi)
        mov r8, 10
        cmp rdi, 0
        jne .check_neg

        mov [rsi], '0'                 ; rdi == 0
        inc rsi
        mov [rsi], 0
        ret

.check_neg:
        jg .start_loop
        mov [rsi], '-'
        inc rsi
        neg rdi
.start_loop:
        push rsi                       ; save starting point (after optional '-'), for string reversing later
.loop:
        cmp rdi, 0
        je .done

        mov rdx, 0                     ; implicit rdx:rax dividend
        mov rax, rdi
        div r8                         ; rax: quotient, rdx: remainder
        add rdx, '0'
        mov [rsi], rdx
        inc rsi
        mov rdi, rax
        jmp .loop

.done:
        mov [rsi], 0
        dec rsi
        pop rdi                        ; now reverse the characters between rdi..rsi
.reverse_loop:
        cmp rsi, rdi
        jle .reverse_done
        mov al, [rdi]
        mov dl, [rsi]
        mov [rsi], al
        mov [rdi], dl
        inc rdi
        dec rsi
        jmp .reverse_loop

.reverse_done:
        ret

; parses an integer from a string, stopping when a non-digit is reached
; clobbers: rdi, rsi, rdx
atoi:                                  ; (const charz* rdi) -> rax
        mov rax, 0
        mov rdx, 1
        cmp [rdi], '-'
        jne .loop
        inc rdi
        mov rdx, -1
.loop:
        movzx rsi, byte [rdi]
        cmp rsi, '0'
        jl .done
        cmp rsi, '9'
        jg .done
        imul rax, 10
        sub rsi, '0'
        add rax, rsi
        inc rdi
        jmp .loop
.done:
        imul rax, rdx
        ret

; clobbers rax, rdi, rsi, rdx
write_stderr_unchecked:                ; (const charz *rdi)
        call strlen
        mov rdx, rax                   ; arg 2: count
        mov rsi, rdi                   ; arg 1: buf
        mov rdi, STDERR                ; arg 0: fd
        mov rax, SYS_WRITE
        syscall
        ret

; clobbers rax, rsi, rdx
open_for_read_or_die:                  ; (const char *rdi) -> rax:fd
        mov rax, SYS_OPEN
; rdi already setup
        mov rsi, O_RDONLY
        mov rdx, 0
        syscall

        cmp rax, 0
        jg .ok

        mov rdi, open_failed_z
        call panic
.ok:
        ret

; reads a line, panics if it can't fit, strips newline, adds NUL, returns count
; clobbers: r8
read_line:                             ; (int rdi, char *rsi, size_t rdx) -> rax
        enter 16, 0                    ; push rbp; mov rbp, rsp; sub rsp, N
        mov r8, 0                      ; r8: characters read so far
.loop:
        cmp rdx, r8                    ; need at least one byte left for NUL
        jle .buf_too_small

        mov rax, SYS_READ
        push rsi
        lea rsi, [rbp - 4]
        push rdx                       ; save remaining count
        mov rdx, 1
        syscall                        ; rdi already correct
        pop rdx
        pop rsi

        cmp rax, 0                     ; did we read anything?
        je .done                       ; eof
        jl .read_failed
        cmp byte [rbp - 4], 0x0a       ; newline?
        je .done

        movzx rax, byte [rbp - 4]      ; we just got 1 byte, store it in buf
        mov [rsi], al
        inc rsi
        inc r8
        jmp .loop

        cmp rax, 0

.done:
        mov [rsi], 0
        mov rax, r8
        leave
        ret

.buf_too_small:
        mov rdi, buf_too_small_z
        call panic

.read_failed:
        mov rdi, read_failed_z
        call panic
