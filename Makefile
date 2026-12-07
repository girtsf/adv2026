AS := nasm
ASFLAGS := -f bin
BINS := day1
BIN_FILES := $(patsubst %,bin/%,$(BINS))
INCLUDES := $(wildcard src/*.inc.asm)

.PHONY: all clean
all: $(BIN_FILES)

clean:
	rm -f $(BIN_FILES)

bin:
	mkdir -p bin

$(BIN_FILES): bin/%: src/%.asm $(INCLUDES) bin
	nasm -I src/ -f bin -o $@ $<
	@chmod +x $@
	@ls -l $@
