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
part2_buf:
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
        mov rbx, input_buf
        call part1
        call part2

        mov rdi, 0
        call exit

read_input:
        mov rdi, [fd]
        mov rsi, input_buf
        mov rdx, input_buf_size
        call read_line
        ret

part1:                                 ; (const char *rbx)-> rax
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
        call print_rax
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

        section .rodata
char_seq:
        db "rvbgyo", 0
        section .text

part2:
        mov rbx, char_seq              ; char*
        mov r12, part2_buf
.loop:
        mov cl, byte [rbx]
        inc rbx
        cmp cl, 0
        je .done

        call count_char
.loop2:  ; add <rax> copies of <cl> to *r12++
        cmp rax, 0
        je .loop
        mov byte [r12], cl
        inc r12
        dec rax
        jmp .loop2
.done:
        mov byte [r12], 0

        mov rbx, part2_buf
        call part1
        ret

; counts number of char $cl in input_buf
count_char:                            ; (char cl) -> rax
        push rbx
        mov rbx, input_buf
        mov rax, 0
.loop:
        cmp byte [rbx], 0
        je .done
        cmp byte [rbx], cl
        jne .skip
        inc rax
.skip:
        inc rbx
        jmp .loop
.done:
        pop rbx
        ret

print_rax:
        push rax
        push rdi
        push rdx
        push rsi

        mov rdi, rax
        mov rsi, line_buf
        call itoa
        call append_newline_to_line_buf
        mov rdi, line_buf
        call write_stdout_or_die

        pop rsi
        pop rdx
        pop rdi
        pop rax
        ret

append_newline_to_line_buf:
        mov rdi, line_buf
        mov al, 0x0a
        call append_char
        ret
        ret
