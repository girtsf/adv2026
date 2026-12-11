        default rel                    ; use RIP-relative addressing by default

        %include 'utils.inc.asm'

        global _start

        section .ro_data

usage_z:
        db "Usage: day2 <input file>", 0x0a, 0

        section .bss
fd:
        resd 1
        line_buf_size equ 256
line_buf:
        resb line_buf_size
        input_buf_size equ 2048
input_buf:
        resb input_buf_size
counts:
        resd 1000

        section .text

_start:
        cmp [rsp], 2                   ; argc is passed in as [rsp]
        je .args_ok
        mov rdi, usage_z
        call panic

.args_ok:
        mov rdi, [rsp + 16]            ; argv[1]
        call open_for_read_or_die
        mov [fd], eax

        call read_input
        call part1
        call print_rax

        mov rdi, 0
        call exit

read_input:
        mov rdi, [fd]
        mov rsi, input_buf
        mov rdx, input_buf_size
        call read_line
        ret

part1:                                 ; -> rax
        mov rbx, input_buf             ; ptr
        mov r9, 0                      ; distance so far
        mov r10, 0                     ; previous color "pos"
.loop:
        mov cl, byte [rbx]
        cmp cl, 0
        je .done
        call color_to_pos
        mov rcx, rax

        call distance_to_previous
        add r9, rax
        mov r10, rcx
        inc rbx
        jmp .loop

.done:
        mov rax, r9
        ret

distance_to_previous:                  ; distance to get from (r10 -> rcx) -> rax
        cmp rcx, r10
        jg .short
        mov rax, rcx
        add rax, 6
        sub rax, r10
        ret
.short:
        mov rax, rcx
        sub rax, r10
        ret

; roygbv -> 012345
color_to_pos:                          ; (char cl) -> rax
        mov rax, 0

        %macro cmp_char_je_done 1
        cmp cl, %1
        je .done
        inc rax
        %endmacro

        cmp_char_je_done 'r'
        cmp_char_je_done 'o'
        cmp_char_je_done 'y'
        cmp_char_je_done 'g'
        cmp_char_je_done 'b'
        cmp_char_je_done 'v'
        int3                           ; shouldn't get here
.done:
        ret

print_rax:
        mov rdi, rax
        mov rsi, line_buf
        call itoa
        call append_newline_to_line_buf
        mov rdi, line_buf
        call write_stdout_or_die

append_newline_to_line_buf:
        mov rdi, line_buf
        mov al, 0x0a
        call append_char
        ret
        ret
