        %include 'header.inc.asm'

        global _start

; constants

; https://www.chromium.org/chromium-os/developer-library/reference/linux-constants/syscalls/
        SYS_WRITE equ 1
        SYS_EXIT equ 60
        STDOUT equ 1

        section .data
meow:
        db "Meow!", 0ah
        meow_len equ $-meow

        section .text

_start:
        mov rax, SYS_WRITE             ; syscall(SYS_WRITE, STDOUT, hello, hello_len)
        mov rdi, STDOUT
        mov rsi, meow
        mov rdx, meow_len
        syscall                        ; sys_write returns number of bytes written
        push rax

        mov rax, SYS_EXIT              ; syscall(SYS_EXIT, ret - meow_len)
        pop rdi
        sub rdi, meow_len
        syscall

%include 'footer.inc.asm'
