        default rel                    ; use RIP-relative addressing by default

        %include 'utils.inc.asm'

        global _start

        section .ro_data

filename_z:
        db "data/day1-sample.txt", 0
usage_z:
        db "Usage: day1 <input file>", 0x0a, 0

        section .bss
fd:
        resd 1
        line_buf_size equ 256
line_buf:
        resb line_buf_size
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

        call read_lines_and_count

        call find_highest3
        call print_rax

        call find_lowest3
        call print_rax

        mov rdi, 0
        call exit

print_rax:
        mov rdi, rax
        mov rsi, line_buf
        call itoa
        call append_newline_to_line_buf
        mov rdi, line_buf
        call write_stdout_or_die
        ret

append_newline_to_line_buf:
        mov rdi, line_buf
        mov al, 0x0a
        call append_char
        ret

; find highest 3 values, multiply them together; clobbers counts
find_highest3:                         ; --> rax
        mov rcx, get_highest_count_index
        call find3
        ret

; find lowest 3 values, multiply them together; clobbers counts
find_lowest3:                          ; --> rax
        mov rcx, get_lowest_count_index
        call find3
        ret

; find 3 values, multiply them together; clobbers counts
find3:                                 ; (finder_func* rcx)--> rax
        push rbx
        push r12
        mov rbx, 1                     ; track the 3 values multiplied together
        mov r12, 0
.loop:
        push rcx
        call rcx
        pop rcx
        imul rbx, rax
        shl rax, 2                     ; clear out that count
        add rax, counts
        mov [rax], 0

        inc r12
        cmp r12, 3
        jl .loop

        mov rax, rbx

        pop r12
        pop rbx
        ret

; find the number with highest count
get_highest_count_index:               ; --> (rax index, ecx value)
        mov ecx, -1                    ; highest so far
        mov rax, 0                     ; highest index
        mov rdx, 0                     ; current index
        mov rsi, counts                ; pointer at current value

.loop:
        cmp dword [rsi], ecx
        jl .skip
        mov ecx, [rsi]
        mov rax, rdx
.skip:
        inc rdx
        add rsi, 4
        cmp rdx, 1000
        jl .loop

        ret

; find the number with lowest non-zero count
get_lowest_count_index:                ; --> (rax index, ecx value)
        mov ecx, 0x7fffffff            ; lowest so far
        mov rax, 0                     ; lowest index
        mov rdx, 0                     ; current index
        mov rsi, counts                ; pointer at current value

.loop:
        cmp dword [rsi], 0
        je .skip
        cmp dword [rsi], ecx
        jg .skip
        mov ecx, [rsi]
        mov rax, rdx
.skip:
        inc rdx
        add rsi, 4
        cmp rdx, 1000
        jl .loop

        ret

; read all lines, increment numbers in 'count'
read_lines_and_count:

.loop:
        call read_and_process_line
        cmp rax, 0
        jne .loop

        ret

; read one line, convert to number, increment count[number]
read_and_process_line:                 ; -> rax = 0 iff eof
        mov rdi, [fd]
        mov rsi, line_buf
        mov rdx, line_buf_size
        call read_line

        cmp rax, 0
        je .out

        mov rdi, line_buf
        call atoi                      ; rax now contains parsed number

        shl rax, 2                     ; multiply by word size (4)
        add rax, counts
        inc [rax]

        mov rax, 1
.out:
        ret
